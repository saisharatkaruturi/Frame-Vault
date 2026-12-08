from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from framevault.db import Base, CreatedAtMixin, IdMixin


class StoredFile(IdMixin, CreatedAtMixin, Base):
    """An immutable original. A DB trigger rejects every UPDATE (FR-ING-5)."""

    __tablename__ = "stored_files"
    __table_args__ = (
        UniqueConstraint("project_id", "kind", "sha256", name="uq_stored_files_project_kind_sha256"),
        CheckConstraint("kind IN ('original_story','reference','export')", name="kind_valid"),
        CheckConstraint("sha256 ~ '^[0-9a-f]{64}$'", name="sha256_hex"),
    )

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"),
                                               index=True, nullable=False)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"),
                                             index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    declared_mime: Mapped[str | None] = mapped_column(String(127))
    detected_type: Mapped[str] = mapped_column(String(16), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)


class ExtractionRun(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "extraction_runs"
    __table_args__ = (
        CheckConstraint("status IN ('succeeded','failed','needs_attention')", name="status_valid"),
    )

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    file_id: Mapped[UUID] = mapped_column(ForeignKey("stored_files.id", ondelete="CASCADE"),
                                          index=True, nullable=False)
    job_id: Mapped[UUID | None] = mapped_column(ForeignKey("jobs.id", ondelete="SET NULL"))
    extractor_name: Mapped[str] = mapped_column(String(40), nullable=False)
    extractor_version: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    error_code: Mapped[str | None] = mapped_column(String(64))
    warnings: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False, default=list)
    stats: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)


class ExtractedBlock(IdMixin, Base):
    __tablename__ = "extracted_blocks"
    __table_args__ = (
        UniqueConstraint("extraction_run_id", "seq", name="uq_extracted_blocks_run_seq"),
        CheckConstraint("kind IN ('paragraph','heading','list_item','table_cell')", name="kind_valid"),
    )

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    extraction_run_id: Mapped[UUID] = mapped_column(ForeignKey("extraction_runs.id", ondelete="CASCADE"),
                                                    nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    paragraph_index: Mapped[int] = mapped_column(Integer, nullable=False)
    table_ref: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    style_name: Mapped[str | None] = mapped_column(String(128))
    text: Mapped[str] = mapped_column(Text, nullable=False)  # NFC-normalized
    original_text: Mapped[str | None] = mapped_column(Text)  # as extracted, only when it differs from text
    page_number: Mapped[int | None] = mapped_column(Integer)  # PDF only; DOCX and TXT have no fixed pages
    scripts: Mapped[list[str]] = mapped_column(ARRAY(String(8)), nullable=False, default=list)
    language_guess: Mapped[str | None] = mapped_column(String(35))
    char_count: Mapped[int] = mapped_column(Integer, nullable=False)
