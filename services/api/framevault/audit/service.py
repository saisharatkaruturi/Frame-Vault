from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from framevault.audit.models import AuditEvent
from framevault.core.request_context import current_request_id


def record_event(db: Session, *, action: str, workspace_id: UUID | None = None,
                 actor_user_id: UUID | None = None, target_type: str | None = None,
                 target_id: UUID | None = None, details: dict[str, Any] | None = None) -> None:
    """Stage an audit event in the caller's transaction (committed with it)."""
    db.add(AuditEvent(
        workspace_id=workspace_id, actor_user_id=actor_user_id, action=action,
        target_type=target_type, target_id=target_id, details=details or {},
        request_id=current_request_id(),
    ))
