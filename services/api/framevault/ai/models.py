from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from framevault.db import Base, CreatedAtMixin, IdMixin


class LLMCall(IdMixin, CreatedAtMixin, Base):
    """One provider attempt (or a policy skip). Never stores prompts or outputs."""

    __tablename__ = "llm_calls"
    __table_args__ = (
        Index("ix_llm_calls_created_at", "created_at"),
        Index("ix_llm_calls_workspace_created", "workspace_id", "created_at"),
        Index("ix_llm_calls_provider_created", "provider", "created_at"),
    )

    call_group_id: Mapped[UUID] = mapped_column(index=True, nullable=False)  # one logical generation
    workspace_id: Mapped[UUID | None] = mapped_column()
    project_id: Mapped[UUID | None] = mapped_column()
    task: Mapped[str] = mapped_column(String(40), nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    model_key: Mapped[str] = mapped_column(String(160), nullable=False)
    requested_model: Mapped[str] = mapped_column(String(128), nullable=False)
    served_model: Mapped[str | None] = mapped_column(String(128))
    account_tier: Mapped[str] = mapped_column(String(8), nullable=False)
    content_class: Mapped[str] = mapped_column(String(32), nullable=False)
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_fallback: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    streamed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)  # succeeded|failed|invalid_output|skipped
    error_code: Mapped[str | None] = mapped_column(String(64))
    error_detail: Mapped[str | None] = mapped_column(String(300))   # provider message; never content
    http_status: Mapped[int | None] = mapped_column(Integer)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reasoning_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    cost_usd: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False, default=Decimal(0))
    cost_source: Mapped[str] = mapped_column(String(12), nullable=False, default="none")  # provider|estimate|none
    provider_request_id: Mapped[str | None] = mapped_column(String(128))


class ProjectAIConsent(IdMixin, CreatedAtMixin, Base):
    """Explicit owner consent to send this project's story content to a provider whose
    tier is free/unvetted. Consent alone never overrides inappropriate data-use terms."""

    __tablename__ = "project_ai_consents"

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    granted_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    terms_source: Mapped[str | None] = mapped_column(String(300))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
