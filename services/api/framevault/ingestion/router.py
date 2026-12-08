from __future__ import annotations

from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Depends, File, Header, Query, Response, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.deps import WorkspaceContext, get_workspace_context
from framevault.ingestion import service
from framevault.ingestion.formats import FORMATS
from framevault.ingestion.schemas import (BlockOut, BlockPage, ExtractionRunList, ExtractionRunOut, FileList,
                                          FileOut, UploadOut)
from framevault.jobs.schemas import JobOut

router = APIRouter(tags=["files"])


@router.post("/projects/{project_id}/files", response_model=UploadOut, status_code=202,
             summary="Upload a story (DOCX, PDF or TXT)",
             responses={200: {"model": UploadOut, "description": "Identical file already uploaded"}})
def upload_file(project_id: UUID, response: Response, file: UploadFile = File(...),
                idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
                ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    key = service.check_idempotency_key(idempotency_key)
    res = service.upload_story(db, ctx, project_id, file.file, file.filename, file.content_type, key)
    if not res.created:
        response.status_code = 200
    return UploadOut(file=FileOut.model_validate(res.file),
                     job=JobOut.model_validate(res.job) if res.job else None, duplicate=not res.created)


def _with_jobs(db: Session, ctx: WorkspaceContext, files: list) -> list[FileOut]:
    jobs = service.latest_extract_jobs(db, ctx, [f.id for f in files])
    return [FileOut.model_validate(f).model_copy(
        update={"latest_job": JobOut.model_validate(jobs[f.id]) if f.id in jobs else None}) for f in files]


@router.get("/projects/{project_id}/files", response_model=FileList)
def list_files(project_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context),
               db: Session = Depends(get_db)):
    return FileList(items=_with_jobs(db, ctx, service.list_files(db, ctx, project_id)))


@router.get("/files/{file_id}", response_model=FileOut)
def get_file(file_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    return _with_jobs(db, ctx, [service.get_file(db, ctx, file_id)])[0]


@router.get("/files/{file_id}/content", response_class=FileResponse)
def download_file(file_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context),
                  db: Session = Depends(get_db)):
    f, path = service.open_content(db, ctx, file_id)
    if not path.is_file():
        raise AppError(410, "file.content_missing", "The stored file is unavailable")
    fmt = FORMATS[f.detected_type]
    disposition = (f"attachment; filename=\"story.{fmt.extension}\"; "
                   f"filename*=UTF-8''{quote(f.original_filename)}")
    return FileResponse(path, media_type=fmt.mime,
                        headers={"Content-Disposition": disposition, "X-Content-Type-Options": "nosniff",
                                 "Cache-Control": "private, no-store"})


@router.get("/files/{file_id}/extractions", response_model=ExtractionRunList)
def list_extractions(file_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context),
                     db: Session = Depends(get_db)):
    runs = service.list_extractions(db, ctx, file_id)
    return ExtractionRunList(items=[ExtractionRunOut.model_validate(r) for r in runs])


@router.post("/files/{file_id}/extractions", response_model=JobOut, status_code=202)
def rerun_extraction(file_id: UUID, response: Response,
                     idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
                     ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    job, created = service.request_extraction(db, ctx, file_id, service.check_idempotency_key(idempotency_key))
    if not created:
        response.status_code = 200
    return JobOut.model_validate(job)


@router.get("/extractions/{run_id}/blocks", response_model=BlockPage)
def list_blocks(run_id: UUID, limit: int = Query(default=100, ge=1, le=500), cursor: str | None = None,
                ctx: WorkspaceContext = Depends(get_workspace_context), db: Session = Depends(get_db)):
    try:
        after = int(cursor) if cursor else None
    except ValueError:
        raise AppError(400, "pagination.bad_cursor", "Invalid cursor") from None
    items, next_cursor = service.list_blocks(db, ctx, run_id, limit, after)
    return BlockPage(items=[BlockOut.model_validate(b) for b in items], next_cursor=next_cursor)
