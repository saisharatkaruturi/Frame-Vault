from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from framevault.audit.service import record_event
from framevault.core.errors import AppError
from framevault.identity.models import AuthSession, User, Workspace, WorkspaceMember
from framevault.identity.security import (
    MIN_PASSWORD_LENGTH,
    hash_password,
    hash_token,
    new_token,
    verify_password,
)


def normalize_email(email: str) -> str:
    return email.strip().lower()


@dataclass(frozen=True)
class Membership:
    workspace_id: UUID
    workspace_name: str
    role: str


@dataclass(frozen=True)
class Principal:
    user: User
    session_id: UUID
    memberships: tuple[Membership, ...]

    def membership(self, workspace_id: UUID) -> Membership | None:
        return next((m for m in self.memberships if m.workspace_id == workspace_id), None)


def create_user_with_workspace(db: Session, *, email: str, password: str, display_name: str,
                               workspace_name: str | None = None) -> tuple[User, Workspace]:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"password must be at least {MIN_PASSWORD_LENGTH} characters")
    email_n = normalize_email(email)
    if db.scalar(select(User.id).where(User.email == email_n)):
        raise ValueError("a user with this email already exists")
    user = User(email=email_n, password_hash=hash_password(password), display_name=display_name.strip())
    db.add(user)
    db.flush()
    ws = Workspace(name=workspace_name or f"{user.display_name}'s workspace", created_by=user.id)
    db.add(ws)
    db.flush()
    db.add(WorkspaceMember(workspace_id=ws.id, user_id=user.id, role="owner"))
    record_event(db, action="user.created", workspace_id=ws.id, actor_user_id=user.id,
                 target_type="user", target_id=user.id)
    db.commit()
    return user, ws


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == normalize_email(email)))
    ok = verify_password(user.password_hash if user else None, password)
    if not ok or user is None or user.disabled_at is not None:
        return None
    return user


def start_session(db: Session, user: User, ttl_hours: int) -> str:
    token = new_token()
    db.add(AuthSession(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=datetime.now(UTC) + timedelta(hours=ttl_hours),
    ))
    record_event(db, action="auth.login", actor_user_id=user.id, target_type="user", target_id=user.id)
    db.commit()
    return token


def load_memberships(db: Session, user_id: UUID) -> tuple[Membership, ...]:
    rows = db.execute(
        select(WorkspaceMember.workspace_id, Workspace.name, WorkspaceMember.role)
        .join(Workspace, Workspace.id == WorkspaceMember.workspace_id)
        .where(WorkspaceMember.user_id == user_id)
        .order_by(WorkspaceMember.created_at, WorkspaceMember.workspace_id)
    ).all()
    return tuple(Membership(r[0], r[1], r[2]) for r in rows)


def resolve_session(db: Session, token: str) -> Principal | None:
    now = datetime.now(UTC)
    row = db.execute(
        select(AuthSession, User)
        .join(User, User.id == AuthSession.user_id)
        .where(AuthSession.token_hash == hash_token(token))
    ).first()
    if row is None:
        return None
    sess, user = row
    if sess.revoked_at is not None or sess.expires_at <= now or user.disabled_at is not None:
        return None
    return Principal(user=user, session_id=sess.id, memberships=load_memberships(db, user.id))


def revoke_session(db: Session, principal: Principal) -> None:
    sess = db.get(AuthSession, principal.session_id)
    if sess and sess.revoked_at is None:
        sess.revoked_at = datetime.now(UTC)
        record_event(db, action="auth.logout", actor_user_id=principal.user.id,
                     target_type="user", target_id=principal.user.id)
        db.commit()


def require_role(membership: Membership, *roles: str) -> None:
    if membership.role not in roles:
        raise AppError(403, "auth.forbidden", "You do not have permission for this action")
