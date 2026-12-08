"""Request dependencies: authentication, CSRF, workspace context (T-1741)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from framevault.core.config import Settings, get_settings
from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.security import tokens_equal
from framevault.identity.service import Membership, Principal, resolve_session

SESSION_COOKIE = "fv_session"
CSRF_COOKIE = "fv_csrf"
CSRF_HEADER = "X-CSRF-Token"
UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def check_origin(request: Request, settings: Settings) -> None:
    origin = request.headers.get("origin")
    if origin is not None and origin not in settings.allowed_origins:
        raise AppError(403, "auth.bad_origin", "Request origin is not allowed")


def get_principal(request: Request, db: Session = Depends(get_db),
                  settings: Settings = Depends(get_settings)) -> Principal:
    token = request.cookies.get(SESSION_COOKIE)
    principal = resolve_session(db, token) if token else None
    if principal is None:
        raise AppError(401, "auth.unauthenticated", "Authentication required")
    if request.method in UNSAFE_METHODS:
        check_origin(request, settings)
        cookie = request.cookies.get(CSRF_COOKIE) or ""
        header = request.headers.get(CSRF_HEADER) or ""
        if not cookie or not header or not tokens_equal(cookie, header):
            raise AppError(403, "auth.csrf_failed", "Missing or invalid CSRF token")
    return principal


@dataclass(frozen=True)
class WorkspaceContext:
    principal: Principal
    membership: Membership

    @property
    def workspace_id(self) -> UUID:
        return self.membership.workspace_id

    @property
    def user_id(self) -> UUID:
        return self.principal.user.id


def get_workspace_context(
    principal: Principal = Depends(get_principal),
    x_workspace_id: str | None = Header(default=None, alias="X-Workspace-ID"),
) -> WorkspaceContext:
    if x_workspace_id:
        try:
            wid = UUID(x_workspace_id)
        except ValueError:
            raise AppError(404, "workspace.not_found", "Workspace not found") from None
        m = principal.membership(wid)
        if m is None:
            raise AppError(404, "workspace.not_found", "Workspace not found")
        return WorkspaceContext(principal, m)
    if not principal.memberships:
        raise AppError(403, "workspace.none", "You are not a member of any workspace")
    return WorkspaceContext(principal, principal.memberships[0])
