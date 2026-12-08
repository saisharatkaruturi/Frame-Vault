"""Story upload, immutable storage, and extraction jobs (M3: FR-ING-1..9).

Every query is scoped by workspace_id. Files whose project is soft-deleted are
treated as not found.
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from framevault.audit.service import record_event
from framevault.core.config import get_settings
from framevault.core.errors import AppError
from framevault.core.ids import uuid7
from framevault.identity.deps import WorkspaceContext
from framevault.identity.service import require_role
from framevault.ingestion import formats
from framevault.ingestion.docx_extract import EXTRACTOR_VERSION
from framevault.ingestion.docx_safety import DocumentRejected
from framevault.ingestion.models import ExtractedBlock, ExtractionRun, StoredFile
from framevault.jobs import queue
from framevault.jobs.models import Job
from framevault.projects.models import Project
from framevault.projects.service import WRITE_ROLES, get_project
from framevault.storage import get_store

EXTRACT_JOB = "extract_text"
_FILE_NOT_FOUND = ("file.not_found", "File not found")
_IDEMPOTENCY_KEY = re.compile(r"^[A-Za-z0-9._:-]{8,100}$")


def safe_filename(name: str | None) -> str:
    """Display name only (never used as a storage path)."""
    base = re.split(r"[\\/]", name or "")[-1]
    base = "".join(ch for ch in unicodedata.normalize("NFC", base) if unicodedata.category(ch)[0] != "C")
    base = base.strip().strip(".") or "story.docx"
    return base[:255]


def check_idempotency_key(key: str | None) -> str | None:
    if key is not None and not _IDEMPOTENCY_KEY.match(key):
        raise AppError(400, "idempotency.invalid_key",
                       "Idempotency-Key must be 8–100 characters: letters, digits, '.', '_', ':' or '-'")
    return key


def _same_file(job: Job, file_id: UUID) -> None:
    if job.payload.get("file_id") != str(file_id):
        raise AppError(409, "idempotency.key_reused", "This Idempotency-Key was already used for a different request")


# -- upload ---------------------------------------------------------------

@dataclass
class UploadResult:
    file: StoredFile
    job: Job | None
    created: bool


def _spool(src: BinaryIO, max_bytes: int, tmp_dir: Path) -> tuple[Path, str, int]:
    """Copy the upload to a temp file, enforcing the size limit while streaming."""
    digest = hashlib.sha256()
    size = 0
    fd, name = tempfile.mkstemp(prefix="upload-", dir=tmp_dir)
    path = Path(name)
    try:
        with os.fdopen(fd, "wb") as out:
            while chunk := src.read(1024 * 1024):
                size += len(chunk)
                if size > max_bytes:
                    raise AppError(413, "upload.too_large",
                                   f"The file is larger than the {max_bytes // (1024 * 1024)} MB limit")
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path, digest.hexdigest(), size


def _latest_extract_job(db: Session, ctx: WorkspaceContext, file_id: UUID) -> Job | None:
    return db.scalar(select(Job).where(Job.workspace_id == ctx.workspace_id, Job.type == EXTRACT_JOB,
                                       Job.payload["file_id"].astext == str(file_id))
                     .order_by(Job.id.desc()).limit(1))


def upload_story(db: Session, ctx: WorkspaceContext, project_id: UUID, src: BinaryIO,
                 filename: str | None, declared_mime: str | None, idempotency_key: str | None) -> UploadResult:
    require_role(ctx.membership, *WRITE_ROLES)
    project = get_project(db, ctx, project_id)
    settings = get_settings()
    store = get_store()
    tmp, sha, size = _spool(src, settings.upload_max_bytes, store.temp_dir())
    try:
        if size == 0:
            raise AppError(422, "upload.corrupt", "The file is empty")
        existing = db.scalar(select(StoredFile).where(
            StoredFile.project_id == project.id, StoredFile.workspace_id == ctx.workspace_id,
            StoredFile.kind == "original_story", StoredFile.sha256 == sha))
        if existing is not None:
            return UploadResult(existing, _latest_extract_job(db, ctx, existing.id), created=False)
        try:
            detected = formats.check(tmp, settings)
        except DocumentRejected as e:
            record_event(db, action="file.rejected", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                         target_type="project", target_id=project.id,
                         details={"code": e.code, "size_bytes": size, "sha256": sha})
            db.commit()
            raise AppError(422, e.code, e.title, e.detail) from None

        file_id = uuid7()
        key = f"objects/{ctx.workspace_id}/{file_id}"
        store.put_file(key, tmp)
        try:
            f = StoredFile(id=file_id, workspace_id=ctx.workspace_id, project_id=project.id, kind="original_story",
                           original_filename=safe_filename(filename), declared_mime=(declared_mime or None) and
                           declared_mime[:127], detected_type=detected, size_bytes=size, sha256=sha,
                           storage_key=key, created_by=ctx.user_id)
            db.add(f)
            db.flush()
            job, _ = queue.enqueue(db, workspace_id=ctx.workspace_id, project_id=project.id, type=EXTRACT_JOB,
                                   payload={"file_id": str(file_id)},
                                   idempotency_key=idempotency_key or f"file:{file_id}:initial",
                                   created_by=ctx.user_id)
            _same_file(job, file_id)
            record_event(db, action="file.uploaded", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                         target_type="file", target_id=file_id,
                         details={"project_id": str(project.id), "size_bytes": size, "sha256": sha})
            db.commit()
        except IntegrityError:
            # A concurrent upload of the same bytes won the race; return its record.
            db.rollback()
            store.discard(key)
            existing = db.scalar(select(StoredFile).where(
                StoredFile.project_id == project.id, StoredFile.kind == "original_story",
                StoredFile.sha256 == sha))
            if existing is None:
                raise
            return UploadResult(existing, _latest_extract_job(db, ctx, existing.id), created=False)
        except BaseException:
            db.rollback()
            store.discard(key)
            raise
        return UploadResult(f, job, created=True)
    finally:
        tmp.unlink(missing_ok=True)


# -- reads ----------------------------------------------------------------

def get_file(db: Session, ctx: WorkspaceContext, file_id: UUID) -> StoredFile:
    f = db.scalar(select(StoredFile).join(Project, Project.id == StoredFile.project_id).where(
        StoredFile.id == file_id, StoredFile.workspace_id == ctx.workspace_id, Project.deleted_at.is_(None)))
    if f is None:
        raise AppError(404, *_FILE_NOT_FOUND)
    return f


def latest_extract_jobs(db: Session, ctx: WorkspaceContext, file_ids: list[UUID]) -> dict[UUID, Job]:
    """The newest extraction job per file, so a client can resume watching it after a reload."""
    if not file_ids:
        return {}
    fid = Job.payload["file_id"].astext
    rows = db.scalars(select(Job).where(Job.workspace_id == ctx.workspace_id, Job.type == EXTRACT_JOB,
                                        fid.in_([str(i) for i in file_ids]))
                      .distinct(fid).order_by(fid, Job.id.desc()))
    return {UUID(j.payload["file_id"]): j for j in rows}


def list_files(db: Session, ctx: WorkspaceContext, project_id: UUID) -> list[StoredFile]:
    get_project(db, ctx, project_id)
    return list(db.scalars(select(StoredFile).where(
        StoredFile.project_id == project_id, StoredFile.workspace_id == ctx.workspace_id)
        .order_by(StoredFile.id.desc())))


def open_content(db: Session, ctx: WorkspaceContext, file_id: UUID) -> tuple[StoredFile, Path]:
    f = get_file(db, ctx, file_id)
    record_event(db, action="file.downloaded", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="file", target_id=f.id)
    db.commit()
    return f, get_store().path(f.storage_key)


def list_extractions(db: Session, ctx: WorkspaceContext, file_id: UUID) -> list[ExtractionRun]:
    get_file(db, ctx, file_id)
    return list(db.scalars(select(ExtractionRun).where(
        ExtractionRun.file_id == file_id, ExtractionRun.workspace_id == ctx.workspace_id)
        .order_by(ExtractionRun.id.desc())))


def list_blocks(db: Session, ctx: WorkspaceContext, run_id: UUID, limit: int,
                after_seq: int | None) -> tuple[list[ExtractedBlock], str | None]:
    run = db.scalar(select(ExtractionRun).where(ExtractionRun.id == run_id,
                                                ExtractionRun.workspace_id == ctx.workspace_id))
    if run is None:
        raise AppError(404, "extraction.not_found", "Extraction not found")
    get_file(db, ctx, run.file_id)  # hides runs of soft-deleted projects
    q = select(ExtractedBlock).where(ExtractedBlock.extraction_run_id == run_id,
                                     ExtractedBlock.workspace_id == ctx.workspace_id)
    if after_seq is not None:
        q = q.where(ExtractedBlock.seq > after_seq)
    rows = list(db.scalars(q.order_by(ExtractedBlock.seq).limit(limit + 1)))
    next_cursor = str(rows[limit - 1].seq) if len(rows) > limit else None
    return rows[:limit], next_cursor


def request_extraction(db: Session, ctx: WorkspaceContext, file_id: UUID,
                       idempotency_key: str | None) -> tuple[Job, bool]:
    require_role(ctx.membership, *WRITE_ROLES)
    f = get_file(db, ctx, file_id)
    job, created = queue.enqueue(db, workspace_id=ctx.workspace_id, project_id=f.project_id, type=EXTRACT_JOB,
                                 payload={"file_id": str(f.id)},
                                 idempotency_key=idempotency_key or f"file:{f.id}:{uuid7()}",
                                 created_by=ctx.user_id)
    _same_file(job, f.id)
    if created:
        record_event(db, action="extraction.requested", workspace_id=ctx.workspace_id,
                     actor_user_id=ctx.user_id, target_type="file", target_id=f.id, details={"job_id": str(job.id)})
    db.commit()
    return job, created


# -- worker ---------------------------------------------------------------

def run_extraction_job(db: Session, job: Job) -> queue.Outcome:
    """Job handler: re-check safety, extract, and stage a new extraction run (FR-ING-9)."""
    started = datetime.now(UTC)
    file_id = UUID(job.payload["file_id"])
    f = db.scalar(select(StoredFile).where(StoredFile.id == file_id, StoredFile.workspace_id == job.workspace_id))
    if f is None:
        return queue.Outcome("failed", error_code="file.not_found", error_detail="The file no longer exists.")
    path = get_store().path(f.storage_key)
    run = ExtractionRun(id=uuid7(), workspace_id=f.workspace_id, file_id=f.id, job_id=job.id,
                        extractor_name=f"framevault-{f.detected_type}", extractor_version=EXTRACTOR_VERSION,
                        started_at=started, status="succeeded")
    try:
        if hashlib.sha256(path.read_bytes()).hexdigest() != f.sha256:
            raise DocumentRejected("upload.corrupt", "The stored original does not match its checksum.")
        settings = get_settings()
        formats.FORMATS[f.detected_type].check(path, settings)
        result = formats.extract(path, f.detected_type, settings)
    except DocumentRejected as e:
        run.status, run.error_code, run.finished_at = "failed", e.code, datetime.now(UTC)
        db.add(run)
        return queue.Outcome("failed", result={"extraction_run_id": str(run.id)},
                             error_code=e.code, error_detail=e.detail)

    run.warnings, run.stats, run.finished_at = result.warnings, result.stats, datetime.now(UTC)
    image_only = bool(result.stats.get("image_only"))
    empty_code = "extraction.image_only" if image_only else "extraction.empty"
    if not result.blocks:
        run.status, run.error_code = "needs_attention", empty_code
    db.add(run)
    db.flush()
    db.add_all(ExtractedBlock(
        workspace_id=f.workspace_id, extraction_run_id=run.id, seq=b.seq, paragraph_index=b.paragraph_index,
        table_ref=b.table_ref, kind=b.kind, style_name=b.style_name and b.style_name[:128], text=b.text,
        page_number=b.page_number, original_text=b.original_text,
        scripts=b.scripts, language_guess=b.language_guess, char_count=b.char_count,
    ) for b in result.blocks)
    record_event(db, action="extraction.finished", workspace_id=f.workspace_id, actor_user_id=job.created_by,
                 target_type="file", target_id=f.id,
                 details={"extraction_run_id": str(run.id), "status": run.status, "blocks": len(result.blocks),
                          "warnings": [w["code"] for w in result.warnings]})
    summary = {"extraction_run_id": str(run.id), "blocks": len(result.blocks),
               "warnings": [w["code"] for w in result.warnings]}
    if run.status == "needs_attention":
        detail = ("This PDF has no text layer; it looks like scanned images. Text recognition (OCR) is not "
                  "available yet. Upload a DOCX, a text PDF or a .txt version instead." if image_only
                  else "No text was found in the document.")
        return queue.Outcome("needs_attention", result=summary, error_code=empty_code, error_detail=detail)
    return queue.Outcome("succeeded", result=summary)
