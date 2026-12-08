"""Project lifecycle. Every query is scoped by workspace_id (T-1681, T-2041)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from framevault.audit.service import record_event
from framevault.core.errors import AppError
from framevault.identity.deps import WorkspaceContext
from framevault.identity.service import require_role
from framevault.projects.models import Project
from framevault.projects.schemas import ProjectCreate, ProjectUpdate

WRITE_ROLES = ("owner", "editor")

_NOT_FOUND = ("project.not_found", "Project not found")


def _get_scoped(db: Session, ctx: WorkspaceContext, project_id: UUID) -> Project:
    p = db.scalar(select(Project).where(
        Project.id == project_id,
        Project.workspace_id == ctx.workspace_id,
        Project.deleted_at.is_(None),
    ))
    if p is None:
        raise AppError(404, *_NOT_FOUND)
    return p


def get_project(db: Session, ctx: WorkspaceContext, project_id: UUID) -> Project:
    return _get_scoped(db, ctx, project_id)


def list_projects(db: Session, ctx: WorkspaceContext, limit: int, cursor: UUID | None) -> tuple[list[Project], str | None]:
    q = select(Project).where(Project.workspace_id == ctx.workspace_id, Project.deleted_at.is_(None))
    if cursor is not None:
        q = q.where(Project.id < cursor)
    rows = list(db.scalars(q.order_by(Project.id.desc()).limit(limit + 1)))
    next_cursor = str(rows[limit - 1].id) if len(rows) > limit else None
    return rows[:limit], next_cursor


def create_project(db: Session, ctx: WorkspaceContext, data: ProjectCreate) -> Project:
    require_role(ctx.membership, *WRITE_ROLES)
    p = Project(workspace_id=ctx.workspace_id, created_by=ctx.user_id, **data.model_dump())
    db.add(p)
    db.flush()
    record_event(db, action="project.created", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="project", target_id=p.id)
    db.commit()
    db.refresh(p)
    return p


def update_project(db: Session, ctx: WorkspaceContext, project_id: UUID, data: ProjectUpdate) -> Project:
    require_role(ctx.membership, *WRITE_ROLES)
    _get_scoped(db, ctx, project_id)
    changes = data.model_dump(exclude_unset=True, exclude={"row_version"})
    if not changes:
        return _get_scoped(db, ctx, project_id)
    result = db.execute(
        update(Project)
        .where(Project.id == project_id, Project.workspace_id == ctx.workspace_id,
               Project.deleted_at.is_(None), Project.row_version == data.row_version)
        .values(**changes, row_version=Project.row_version + 1, updated_at=datetime.now(UTC))
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:  # type: ignore[attr-defined]
        db.rollback()
        raise AppError(409, "project.version_conflict",
                       "This project was changed elsewhere. Reload and try again.")
    record_event(db, action="project.updated", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="project", target_id=project_id, details={"fields": sorted(changes)})
    db.commit()
    db.expire_all()
    return _get_scoped(db, ctx, project_id)


def delete_project(db: Session, ctx: WorkspaceContext, project_id: UUID, confirm_title: str) -> None:
    p = _get_scoped(db, ctx, project_id)
    require_role(ctx.membership, "owner")
    if confirm_title.strip() != p.title:
        raise AppError(422, "project.confirmation_mismatch", "Type the project title exactly to confirm deletion")
    p.deleted_at = datetime.now(UTC)
    record_event(db, action="project.deleted", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="project", target_id=p.id)
    db.commit()
