"""Worker loop: lease a job, run its handler, commit handler writes with the result.

Run with ``python -m framevault.cli worker``. Tests call ``run_once`` directly.
"""

from __future__ import annotations

import logging
import os
import socket
import time
from collections.abc import Callable

from sqlalchemy.orm import Session

from framevault.core.config import get_settings
from framevault.core.ids import uuid7
from framevault.db import get_sessionmaker
from framevault.jobs.models import Job
from framevault.jobs.queue import Outcome, finish, lease, release_after_error

log = logging.getLogger("framevault.worker")

Handler = Callable[[Session, Job], Outcome]


def handlers() -> dict[str, Handler]:
    from framevault.ingestion.service import EXTRACT_JOB, run_extraction_job

    return {EXTRACT_JOB: run_extraction_job}


def default_worker_id() -> str:
    return f"{socket.gethostname()[:30]}:{os.getpid()}:{uuid7().hex[-8:]}"


def run_once(worker_id: str | None = None, registry: dict[str, Handler] | None = None) -> Job | None:
    """Process at most one job. Returns the leased job (or None if the queue was empty)."""
    worker_id = worker_id or default_worker_id()
    registry = registry if registry is not None else handlers()
    settings = get_settings()
    with get_sessionmaker()() as db:
        job = lease(db, worker_id, settings.job_lease_seconds, tuple(registry))
        if job is None:
            return None
        log.info("job_started", extra={"job_id": str(job.id), "job_type": job.type, "attempt": job.attempts})
        try:
            outcome = registry[job.type](db, job)
        except Exception as exc:  # noqa: BLE001 - any handler failure is recorded, not propagated
            log.exception("job_error", extra={"job_id": str(job.id), "error_type": type(exc).__name__})
            release_after_error(db, job, worker_id, type(exc).__name__)
            return job
        if finish(db, job, worker_id, outcome):
            db.commit()
            log.info("job_finished", extra={"job_id": str(job.id), "status": outcome.status})
        else:
            db.rollback()  # lease lost: another worker owns this job now
            log.warning("job_lease_lost", extra={"job_id": str(job.id)})
        return job


def run_forever(stop: Callable[[], bool] = lambda: False) -> None:
    worker_id = default_worker_id()
    poll = get_settings().job_poll_seconds
    log.info("worker_started", extra={"worker_id": worker_id})
    while not stop():
        try:
            if run_once(worker_id) is None:
                time.sleep(poll)
        except Exception:  # noqa: BLE001 - e.g. database restart; keep the worker alive
            log.exception("worker_loop_error")
            time.sleep(min(30.0, poll * 5))
