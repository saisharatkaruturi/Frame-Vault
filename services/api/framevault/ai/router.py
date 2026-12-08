"""AI status (quota/spend monitoring) and per-project provider consent endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from framevault.ai.factory import get_orchestrator
from framevault.ai.models import ProjectAIConsent
from framevault.ai.orchestrator import LLMOrchestrator
from framevault.ai.policy import ineligibility_reason
from framevault.ai.types import ContentClass
from framevault.audit.service import record_event
from framevault.core.errors import AppError
from framevault.db import get_db
from framevault.identity.deps import WorkspaceContext, get_workspace_context
from framevault.identity.service import require_role
from framevault.projects.service import get_project

router = APIRouter(tags=["ai"])


class ProviderStatus(BaseModel):
    name: str
    configured: bool
    configured_tier: str
    effective_tier: str
    confidential_story_allowed_without_consent: bool
    blocked_reason: str | None
    requests_today: int
    daily_request_limit: int | None


class RouteStatus(BaseModel):
    task: str
    primary: str
    fallbacks: list[str]
    allow_downgrade: bool
    status: str


class AIStatus(BaseModel):
    providers: list[ProviderStatus]
    routes: list[RouteStatus]
    spend_today_usd_global: float
    spend_today_usd_workspace: float
    daily_budget_usd_global: float
    daily_budget_usd_workspace: float


@router.get("/ai/status", response_model=AIStatus)
def ai_status(ctx: WorkspaceContext = Depends(get_workspace_context),
              orch: LLMOrchestrator = Depends(get_orchestrator)) -> AIStatus:
    cfg = orch.config
    providers = []
    for name, pcfg in cfg.providers.items():
        tier = orch.effective_tier(name)
        reason = ineligibility_reason(provider=name, provider_cfg=pcfg, effective_tier=tier,
                                      content_class=ContentClass.CONFIDENTIAL_STORY,
                                      consented_providers=frozenset())
        providers.append(ProviderStatus(
            name=name, configured=name in orch.providers, configured_tier=pcfg.account_tier,
            effective_tier=tier, confidential_story_allowed_without_consent=reason is None,
            blocked_reason=reason, requests_today=orch.ledger.requests_today(provider=name),
            daily_request_limit=pcfg.daily_request_limit))
    routes = [RouteStatus(task=t.value, primary=r.primary, fallbacks=r.fallbacks,
                          allow_downgrade=r.allow_downgrade, status=r.status) for t, r in cfg.routes.items()]
    return AIStatus(providers=providers, routes=routes,
                    spend_today_usd_global=orch.ledger.spend_today(),
                    spend_today_usd_workspace=orch.ledger.spend_today(ctx.workspace_id),
                    daily_budget_usd_global=cfg.budget.daily_usd_global,
                    daily_budget_usd_workspace=cfg.budget.daily_usd_per_workspace)


class ConsentIn(BaseModel):
    provider: str


class ConsentOut(BaseModel):
    provider: str
    granted_at: datetime
    terms_source: str | None
    note: str


@router.get("/projects/{project_id}/ai-consents", response_model=list[ConsentOut])
def list_consents(project_id: UUID, ctx: WorkspaceContext = Depends(get_workspace_context),
                  db: Session = Depends(get_db), orch: LLMOrchestrator = Depends(get_orchestrator)):
    get_project(db, ctx, project_id)
    rows = db.scalars(select(ProjectAIConsent).where(ProjectAIConsent.project_id == project_id,
                                                     ProjectAIConsent.revoked_at.is_(None)))
    return [_consent_out(r, orch) for r in rows]


@router.post("/projects/{project_id}/ai-consents", response_model=ConsentOut, status_code=201)
def grant_consent(project_id: UUID, body: ConsentIn, ctx: WorkspaceContext = Depends(get_workspace_context),
                  db: Session = Depends(get_db), orch: LLMOrchestrator = Depends(get_orchestrator)):
    get_project(db, ctx, project_id)
    require_role(ctx.membership, "owner")
    pcfg = orch.config.providers.get(body.provider)
    if pcfg is None:
        raise AppError(422, "ai.unknown_provider", "Unknown provider")
    existing = db.scalar(select(ProjectAIConsent).where(ProjectAIConsent.project_id == project_id,
                                                        ProjectAIConsent.provider == body.provider,
                                                        ProjectAIConsent.revoked_at.is_(None)))
    if existing:
        return _consent_out(existing, orch)
    policy = pcfg.data_policy.get(orch.effective_tier(body.provider))  # type: ignore[call-overload]
    row = ProjectAIConsent(workspace_id=ctx.workspace_id, project_id=project_id, provider=body.provider,
                           granted_by=ctx.user_id, terms_source=policy.source if policy else None)
    db.add(row)
    record_event(db, action="ai.consent_granted", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                 target_type="project", target_id=project_id, details={"provider": body.provider})
    db.commit()
    db.refresh(row)
    return _consent_out(row, orch)


@router.delete("/projects/{project_id}/ai-consents/{provider}", status_code=204)
def revoke_consent(project_id: UUID, provider: str, ctx: WorkspaceContext = Depends(get_workspace_context),
                   db: Session = Depends(get_db)):
    get_project(db, ctx, project_id)
    require_role(ctx.membership, "owner")
    rows = db.scalars(select(ProjectAIConsent).where(ProjectAIConsent.project_id == project_id,
                                                     ProjectAIConsent.provider == provider,
                                                     ProjectAIConsent.revoked_at.is_(None))).all()
    for r in rows:
        r.revoked_at = datetime.now(UTC)
    if rows:
        record_event(db, action="ai.consent_revoked", workspace_id=ctx.workspace_id, actor_user_id=ctx.user_id,
                     target_type="project", target_id=project_id, details={"provider": provider})
    db.commit()
    return Response(status_code=204)


def _consent_out(r: ProjectAIConsent, orch: LLMOrchestrator) -> ConsentOut:
    pcfg = orch.config.providers.get(r.provider)
    reason = None
    if pcfg is not None:
        reason = ineligibility_reason(provider=r.provider, provider_cfg=pcfg,
                                      effective_tier=orch.effective_tier(r.provider),
                                      content_class=ContentClass.CONFIDENTIAL_STORY,
                                      consented_providers=frozenset({r.provider}))
    note = ("Consent recorded. Story content may be sent to this provider." if reason is None else
            f"Consent recorded, but story content is still blocked: {reason}. "
            "Consent cannot override data-use terms that allow training or human review.")
    return ConsentOut(provider=r.provider, granted_at=r.created_at, terms_source=r.terms_source, note=note)
