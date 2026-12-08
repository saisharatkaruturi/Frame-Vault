from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from framevault.audit.service import record_event
from framevault.core.config import Settings, get_settings
from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.deps import CSRF_COOKIE, SESSION_COOKIE, check_origin, get_principal
from framevault.identity.security import new_token
from framevault.identity.service import (MIN_PASSWORD_LENGTH, Principal, authenticate, create_user_with_workspace,
                                         normalize_email, resolve_session, revoke_session, start_session)
from framevault.identity.throttle import LoginThrottle

router = APIRouter(prefix="/auth", tags=["auth"])

_throttle: LoginThrottle | None = None


def get_throttle(settings: Settings = Depends(get_settings)) -> LoginThrottle:
    global _throttle
    if _throttle is None:
        _throttle = LoginThrottle(settings.login_max_failures, settings.login_window_seconds)
    return _throttle


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=1024)


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=1024)
    display_name: str = Field(min_length=1, max_length=100)


class WorkspaceOut(BaseModel):
    id: UUID
    name: str
    role: str


class MeOut(BaseModel):
    id: UUID
    email: str
    display_name: str
    workspaces: list[WorkspaceOut]


def _me(p: Principal) -> MeOut:
    return MeOut(
        id=p.user.id, email=p.user.email, display_name=p.user.display_name,
        workspaces=[WorkspaceOut(id=m.workspace_id, name=m.workspace_name, role=m.role) for m in p.memberships],
    )


@router.post("/login", response_model=MeOut)
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db),
          settings: Settings = Depends(get_settings), throttle: LoginThrottle = Depends(get_throttle)) -> MeOut:
    check_origin(request, settings)
    ip = request.client.host if request.client else "unknown"
    keys = (f"email:{normalize_email(body.email)}", f"ip:{ip}")
    retry = throttle.retry_after(*keys)
    if retry is not None:
        raise AppError(429, "rate_limited", "Too many attempts. Try again later.",
                       headers={"Retry-After": str(retry)})
    user = authenticate(db, body.email, body.password)
    if user is None:
        throttle.record_failure(*keys)
        record_event(db, action="auth.login_failed", target_type="user")
        db.commit()
        raise AppError(401, "auth.invalid_credentials", "Email or password is incorrect")
    throttle.reset(*keys)
    return _open_session(db, user, response, settings)


def _open_session(db: Session, user, response: Response, settings: Settings) -> MeOut:
    token = start_session(db, user, settings.session_ttl_hours)
    max_age = settings.session_ttl_hours * 3600
    response.set_cookie(SESSION_COOKIE, token, max_age=max_age, httponly=True,
                        secure=settings.secure_cookies, samesite="lax", path="/")
    # Double-submit CSRF token: readable by the web app, echoed in X-CSRF-Token.
    response.set_cookie(CSRF_COOKIE, new_token(), max_age=max_age, httponly=False,
                        secure=settings.secure_cookies, samesite="lax", path="/")
    principal = resolve_session(db, token)
    assert principal is not None
    return _me(principal)


@router.post("/register", response_model=MeOut, status_code=201)
def register(body: RegisterIn, request: Request, response: Response, db: Session = Depends(get_db),
             settings: Settings = Depends(get_settings), throttle: LoginThrottle = Depends(get_throttle)) -> MeOut:
    """Self-service sign-up (D-020): creates the user and a personal workspace, then signs in."""
    check_origin(request, settings)
    if not settings.registration_enabled:
        raise AppError(403, "auth.registration_disabled", "Sign-up is turned off. Ask an administrator for an account.")
    ip = request.client.host if request.client else "unknown"
    key = f"register:{ip}"
    retry = throttle.retry_after(key)
    if retry is not None:
        raise AppError(429, "rate_limited", "Too many sign-up attempts. Try again later.",
                       headers={"Retry-After": str(retry)})
    throttle.record_failure(key)  # every attempt counts toward the per-IP sign-up limit
    name = body.display_name.strip()
    if not name:
        raise AppError(422, "auth.invalid_name", "Enter your name")
    try:
        user, _ = create_user_with_workspace(db, email=body.email, password=body.password, display_name=name)
    except (ValueError, IntegrityError):  # IntegrityError: a concurrent sign-up with the same email
        db.rollback()
        raise AppError(409, "auth.email_taken", "An account with this email already exists. Sign in instead.") from None
    return _open_session(db, user, response, settings)


@router.post("/logout", status_code=204)
def logout(response: Response, principal: Principal = Depends(get_principal), db: Session = Depends(get_db)):
    revoke_session(db, principal)
    response.delete_cookie(SESSION_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")
    response.status_code = 204
    return response


@router.get("/me", response_model=MeOut)
def me(principal: Principal = Depends(get_principal)) -> MeOut:
    return _me(principal)
