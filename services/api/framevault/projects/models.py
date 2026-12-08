from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from framevault.db import Base, CreatedAtMixin, IdMixin


class Project(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("paper_size IN ('letter','a4')", name="paper_size_valid"),
        CheckConstraint("preservation_mode IN ('strict','flexible')", name="preservation_mode_valid"),
        CheckConstraint("char_length(title) BETWEEN 1 AND 200", name="title_length"),
    )

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"),
                                               index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    logline: Mapped[str | None] = mapped_column(Text)
    primary_language: Mapped[str] = mapped_column(String(35), nullable=False)
    dialogue_languages: Mapped[list[str]] = mapped_column(ARRAY(String(35)), nullable=False, default=list)
    format_profile: Mapped[str] = mapped_column(String(64), nullable=False)
    paper_size: Mapped[str] = mapped_column(String(8), nullable=False)
    preservation_mode: Mapped[str] = mapped_column(String(16), nullable=False, default="strict")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    row_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now(), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
