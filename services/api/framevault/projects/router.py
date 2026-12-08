from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.deps import WorkspaceContext, get_workspace_context
from framevault.projects import service
from framevault.projects.schemas import ProjectCreate, ProjectDelete, ProjectOut, ProjectPage, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=ProjectPage)
def list_projects(limit: int = Query(default=50, ge=1, le=200), cursor: str | None = None,
                  ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    try:
        cur = UUID(cursor) if cursor else None
    except ValueError:
        raise AppError(400, "pagination.bad_cursor", "Invalid cursor") from None
    items, next_cursor = service.list_projects(db, ctx, limit, cur)
    return ProjectPage(items=[ProjectOut.model_validate(p) for p in items], next_cursor=next_cursor)


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(body: ProjectCreate, ctx: WorkspaceContext = Depends(get_workspace_context),
                   db: Session = Depends(get_db)):
    return ProjectOut.model_validate(service.create_project(db, ctx, body))


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context),
                db: Session = Depends(get_db)):
    return ProjectOut.model_validate(service.get_project(db, ctx, project_id))


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(project_id: UUID, body: ProjectUpdate,
                   ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    return ProjectOut.model_validate(service.update_project(db, ctx, project_id, body))


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: UUID, body: ProjectDelete,
                   ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    service.delete_project(db, ctx, project_id, body.confirm_title)
    return Response(status_code=204)
