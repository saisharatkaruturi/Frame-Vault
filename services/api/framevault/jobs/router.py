from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from framevault.audit.service import record_event
from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.deps import WorkspaceContext, get_workspace_context
from framevault.identity.service import require_role
from framevault.jobs import queue
from framevault.jobs.models import Job
from framevault.jobs.schemas import JobOut
from framevault.projects.models import Project
from framevault.projects.service import WRITE_ROLES

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _get_job(db: Session, ctx: WorkspaceContext, job_id: UUID) -> Job:
    job = db.scalar(select(Job).outerjoin(Project, Project.id == Job.project_id).where(
        Job.id == job_id, Job.workspace_id == ctx.workspace_id, Project.deleted_at.is_(None)))
    if job is None:
        raise AppError(404, "job.not_found", "Job not found")
    return job


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    return JobOut.model_validate(_get_job(db, ctx, job_id))


@router.post("/{job_id}/retry", response_model=JobOut, status_code=202)
def retry_job(job_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    require_role(ctx.membership, *WRITE_ROLES)
    job = db.scalar(select(Job).where(Job.id == _get_job(db, ctx, job_id).id).with_for_update())
    assert job is not None
    if job.status not in queue.RETRYABLE_FROM:
        raise AppError(409, "job.not_retryable", "Only failed jobs or jobs that need attention can be retried")
    queue.requeue(db, job)
    record_event(db, action="job.retried", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="job", target_id=job.id)
    db.commit()
    db.refresh(job)
    return JobOut.model_validate(job)
