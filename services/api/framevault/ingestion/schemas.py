from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, computed_field

from framevault.jobs.schemas import JobOut


class FileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    kind: str
    original_filename: str
    detected_type: str
    size_bytes: int
    sha256: str
    created_at: datetime
    latest_job: JobOut | None = None  # newest extraction job for this file


class UploadOut(BaseModel):
    file: FileOut
    job: JobOut | None
    duplicate: bool


class FileList(BaseModel):
    items: list[FileOut]


class ExtractionRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    file_id: UUID
    job_id: UUID | None
    extractor_name: str
    extractor_version: str
    status: str
    started_at: datetime
    finished_at: datetime
    error_code: str | None
    warnings: list[dict[str, Any]]
    stats: dict[str, Any]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def provenance(self) -> str:
        """"page" for PDF; "paragraph" for DOCX and TXT, which have no fixed pages (FR-ING-7)."""
        return str(self.stats.get("provenance", "paragraph"))


class ExtractionRunList(BaseModel):
    items: list[ExtractionRunOut]


class BlockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    seq: int
    paragraph_index: int
    table_ref: dict[str, int] | None
    kind: str
    style_name: str | None
    text: str
    original_text: str | None
    page_number: int | None
    scripts: list[str]
    language_guess: str | None
    char_count: int


class BlockPage(BaseModel):
    items: list[BlockOut]
    next_cursor: str | None
