"""Usage ledger: request/token/cost tracking and daily quota/spend queries.

Writes use their own short transaction so attempts are recorded even if the
caller's transaction later rolls back (we still paid for the call).
"""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from framevault.ai.models import LLMCall, ProjectAIConsent


def utc_day_start(now: datetime | None = None) -> datetime:
    now = now or datetime.now(UTC)
    return now.astimezone(UTC).replace(hour=0, minute=0, second=0, microsecond=0)


class UsageLedger:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._sf = session_factory

    def record(self, **fields) -> None:
        cost = fields.pop("cost_usd", 0.0) or 0.0
        with self._sf() as s, s.begin():
            s.add(LLMCall(cost_usd=Decimal(str(round(cost, 6))), **fields))

    def spend_today(self, workspace_id: UUID | None = None) -> float:
        q = select(func.coalesce(func.sum(LLMCall.cost_usd), 0)).where(LLMCall.created_at >= utc_day_start())
        if workspace_id is not None:
            q = q.where(LLMCall.workspace_id == workspace_id)
        with self._sf() as s:
            return float(s.scalar(q) or 0)

    def requests_today(self, *, provider: str | None = None, model_key: str | None = None) -> int:
        q = select(func.count()).select_from(LLMCall).where(
            LLMCall.created_at >= utc_day_start(), LLMCall.status != "skipped")
        if provider:
            q = q.where(LLMCall.provider == provider)
        if model_key:
            q = q.where(LLMCall.model_key == model_key)
        with self._sf() as s:
            return int(s.scalar(q) or 0)

    def consented_providers(self, project_id: UUID | None) -> frozenset[str]:
        if project_id is None:
            return frozenset()
        with self._sf() as s:
            rows = s.scalars(select(ProjectAIConsent.provider).where(
                ProjectAIConsent.project_id == project_id, ProjectAIConsent.revoked_at.is_(None)))
            return frozenset(rows)
