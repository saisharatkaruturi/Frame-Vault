"""Postgres-backed job queue (TECHNICAL_DESIGN §1, NFR-REL-1).

* ``enqueue`` runs inside the caller's transaction, so a job is committed
  together with the domain row it belongs to (no lost jobs).
* ``lease`` claims one ready job with ``FOR UPDATE SKIP LOCKED``. A job whose
  worker died is re-leased once its lease expires.
* Completion is conditional on still holding the lease, so a worker that lost
  its lease can never overwrite the result of the worker that took over.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import and_, or_, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from framevault.core.ids import uuid7
from framevault.core.request_context import current_request_id
from framevault.jobs.models import Job

RETRYABLE_FROM = ("failed", "needs_attention")


@dataclass
class Outcome:
    """What a job handler reports. Handler writes are committed with it."""

    status: str  # succeeded | failed | needs_attention
    result: dict[str, Any] = field(default_factory=dict)
    error_code: str | None = None
    error_detail: str | None = None


def enqueue(db: Session, *, workspace_id: UUID, project_id: UUID | None, type: str,
            payload: dict[str, Any], idempotency_key: str, created_by: UUID | None,
            max_attempts: int = 3) -> tuple[Job, bool]:
    """Insert a job unless one with the same idempotency key exists. Returns (job, created)."""
    new_id = uuid7()
    inserted = db.execute(
        insert(Job).values(
            id=new_id, workspace_id=workspace_id, project_id=project_id, type=type, status="queued",
            idempotency_key=idempotency_key, payload=payload, attempts=0, max_attempts=max_attempts,
            created_by=created_by, correlation_id=current_request_id(),
        ).on_conflict_do_nothing(constraint="uq_jobs_idempotency").returning(Job.id)
    ).scalar()
    job = db.scalar(select(Job).where(Job.workspace_id == workspace_id, Job.type == type,
                                      Job.idempotency_key == idempotency_key))
    assert job is not None
    return job, inserted is not None


def _now(db: Session) -> datetime:
    return db.execute(text("SELECT now()")).scalar_one()


def lease(db: Session, worker_id: str, lease_seconds: int, types: tuple[str, ...] | None = None) -> Job | None:
    """Claim the next ready job and commit the claim."""
    now = _now(db)
    # Jobs whose worker died after the last allowed attempt are failed, not re-run.
    db.execute(
        update(Job)
        .where(Job.status == "running", Job.lease_expires_at < now, Job.attempts >= Job.max_attempts)
        .values(status="failed", error_code="job.lease_expired", lease_owner=None, lease_expires_at=None,
                finished_at=now,
                error_detail="The worker stopped responding and no attempts remain.")
    )
    ready = or_(
        and_(Job.status == "queued", Job.run_after <= now),
        and_(Job.status == "running", Job.lease_expires_at < now, Job.attempts < Job.max_attempts),
    )
    q = select(Job.id).where(ready)
    if types:
        q = q.where(Job.type.in_(types))
    candidate = q.order_by(Job.run_after, Job.id).limit(1).with_for_update(skip_locked=True).scalar_subquery()
    job_id = db.execute(
        update(Job).where(Job.id == candidate)
        .values(status="running", attempts=Job.attempts + 1, lease_owner=worker_id,
                lease_expires_at=now + timedelta(seconds=lease_seconds), started_at=now, finished_at=None)
        .returning(Job.id)
    ).scalar()
    db.commit()
    if job_id is None:
        return None
    return db.get(Job, job_id, populate_existing=True)


def finish(db: Session, job: Job, worker_id: str, outcome: Outcome) -> bool:
    """Stage the final state if this worker still holds the lease. Caller commits."""
    res = db.execute(
        update(Job)
        .where(Job.id == job.id, Job.status == "running", Job.lease_owner == worker_id)
        .values(status=outcome.status, result=outcome.result, error_code=outcome.error_code,
                error_detail=(outcome.error_detail or None) and outcome.error_detail[:300],
                lease_owner=None, lease_expires_at=None, updated_at=datetime.now(UTC),
                finished_at=datetime.now(UTC))
        .execution_options(synchronize_session=False)
    )
    return res.rowcount == 1  # type: ignore[attr-defined]


def release_after_error(db: Session, job: Job, worker_id: str, error_type: str) -> None:
    """After an unexpected handler error: back off and retry, or fail when attempts are used up."""
    db.rollback()
    fresh = db.get(Job, job.id, populate_existing=True)
    if fresh is None or fresh.status != "running" or fresh.lease_owner != worker_id:
        return
    if fresh.attempts >= fresh.max_attempts:
        values: dict[str, Any] = {"status": "failed", "error_code": "internal", "finished_at": datetime.now(UTC),
                                  "error_detail": f"Unexpected error ({error_type}); no attempts remain."}
    else:
        delay = min(300, 5 * 2 ** (fresh.attempts - 1))
        values = {"status": "queued", "run_after": _now(db) + timedelta(seconds=delay),
                  "error_code": "internal", "error_detail": f"Unexpected error ({error_type}); will retry."}
    db.execute(update(Job).where(Job.id == job.id, Job.lease_owner == worker_id)
               .values(**values, lease_owner=None, lease_expires_at=None, updated_at=datetime.now(UTC))
               .execution_options(synchronize_session=False))
    db.commit()


def requeue(db: Session, job: Job) -> Job:
    """User-initiated retry of a failed job (caller has checked access). Caller commits."""
    job.status = "queued"
    job.attempts = 0
    job.error_code = None
    job.error_detail = None
    job.result = None
    job.started_at = None
    job.finished_at = None
    job.run_after = _now(db)
    return job
