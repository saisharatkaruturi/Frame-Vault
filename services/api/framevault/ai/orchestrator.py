"""Centralized LLM orchestration (D-016).

Responsibilities: task-based routing, data-use policy gate, budget and daily-quota
enforcement, retries with exponential backoff, provider fallback (with no silent
downgrade where forbidden), structured-output validation with bounded repair, and
recording provider/model/latency/tokens/cost/errors for every attempt.
"""

from __future__ import annotations

import json
import logging
import random
import re
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from framevault.ai.config import LLMConfig, ModelConfig, ProviderConfig, RouteConfig
from framevault.ai.errors import (
    AllCandidatesFailed,
    AttemptRecord,
    BudgetExceeded,
    GenerationStopped,
    NoEligibleModel,
    ProviderError,
    QuotaExhausted,
    SkipReason,
    StreamInterrupted,
)
from framevault.ai.ledger import UsageLedger
from framevault.ai.policy import ineligibility_reason
from framevault.ai.providers.base import LLMProvider
from framevault.ai.types import CallContext, LLMRequest, Message, ProviderResponse, Role, Task, Usage
from framevault.core.ids import uuid7

log = logging.getLogger("framevault.ai")

Validator = Callable[[Any], Any]
_FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL)


class OutputInvalid(Exception):
    code = "llm.output_invalid"


@dataclass
class LLMResult:
    task: Task
    text: str
    parsed: Any
    provider: str
    model_key: str
    requested_model: str
    served_model: str | None
    usage: Usage
    cost_usd: float
    cost_source: str
    latency_ms: int
    call_group_id: UUID
    fallback_used: bool
    attempts: list[AttemptRecord] = field(default_factory=list)
    skipped: list[SkipReason] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class _Candidate:
    key: str
    model: ModelConfig
    provider_cfg: ProviderConfig
    provider: LLMProvider


class LLMOrchestrator:
    def __init__(self, config: LLMConfig, providers: dict[str, LLMProvider], ledger: UsageLedger, *,
                 sleep: Callable[[float], None] = time.sleep, rng: Callable[[], float] = random.random,
                 clock: Callable[[], float] = time.monotonic):
        self.config = config
        self.providers = providers
        self.ledger = ledger
        self._sleep, self._rng, self._clock = sleep, rng, clock
        self._cooldown_until: dict[str, float] = {}   # model_key -> monotonic deadline
        self._observed_free: set[str] = set()         # providers observed to be on a free tier

    # ------------------------------------------------------------ public API
    def effective_tier(self, provider: str) -> str:
        """Configured tier, downgraded to 'free' if the provider has told us it is free."""
        if provider in self._observed_free:
            return "free"
        return self.config.providers[provider].account_tier

    def run(self, task: Task, request: LLMRequest, ctx: CallContext, *,
            validator: Validator | None = None) -> LLMResult:
        route = self.config.routes[task]
        group = uuid7()
        attempts: list[AttemptRecord] = []
        warnings: list[str] = []
        candidates, skipped = self._plan(task, route, request, ctx, group)
        structured = request.json_schema is not None or validator is not None
        last_error: Exception | None = None

        for idx, cand in enumerate(candidates):
            reason = self._late_skip_reason(cand, request, ctx)
            if reason:
                skipped.append(SkipReason(cand.key, reason))
                self._record_skip(task, cand, request, ctx, group, reason, idx > 0)
                continue
            req = request
            repairs_left = route.max_repairs
            attempt_no = 0
            while attempt_no < route.max_attempts_per_model:
                attempt_no += 1
                warnings += self._check_budget(ctx, cand, req, route)
                t0 = self._clock()
                try:
                    resp = cand.provider.generate(req, model=cand.model.name,
                                                  max_output_tokens=self._max_tokens(route, request),
                                                  temperature=self._temperature(route, request))
                except ProviderError as e:
                    latency = self._ms(t0)
                    last_error = e
                    attempts.append(self._record_failure(task, cand, request, ctx, group, attempt_no, idx > 0,
                                                         e, latency))
                    if not e.fallback_ok:
                        raise GenerationStopped(e, attempts) from e
                    if isinstance(e, QuotaExhausted):
                        self._on_quota_exhausted(cand, e)
                        break
                    if e.retryable and attempt_no < route.max_attempts_per_model:
                        delay = self._backoff(attempt_no, e.retry_after)
                        if delay is None:
                            self._cooldown(cand.key, e.retry_after)
                            break
                        self._sleep(delay)
                        continue
                    break
                latency = self._ms(t0)
                cost, cost_source = self._cost(cand.model, resp.usage)
                if structured:
                    try:
                        parsed = self._validate(resp, validator)
                    except OutputInvalid as inv:
                        last_error = inv
                        attempts.append(self._record(task, cand, request, ctx, group, attempt_no, idx > 0,
                                                     "invalid_output", resp=resp, latency=latency, cost=cost,
                                                     cost_source=cost_source, error_code=OutputInvalid.code,
                                                     error_detail=str(inv)[:300]))
                        if repairs_left > 0:
                            repairs_left -= 1
                            attempt_no -= 1  # repairs do not consume transport retries
                            req = self._repair_request(request, resp.text, str(inv))
                            continue
                        break
                else:
                    parsed = None
                attempts.append(self._record(task, cand, request, ctx, group, attempt_no, idx > 0, "succeeded",
                                             resp=resp, latency=latency, cost=cost, cost_source=cost_source))
                fallback_used = idx > 0 or cand.key != route.primary
                if fallback_used:
                    warnings.append(f"fallback used: {route.primary} -> {cand.key}")
                return LLMResult(task=task, text=resp.text, parsed=parsed, provider=cand.provider.name,
                                 model_key=cand.key, requested_model=cand.model.name,
                                 served_model=resp.served_model, usage=resp.usage, cost_usd=cost,
                                 cost_source=cost_source, latency_ms=latency, call_group_id=group,
                                 fallback_used=fallback_used, attempts=attempts, skipped=skipped,
                                 warnings=warnings)
        if not attempts:
            raise NoEligibleModel(task, skipped)
        raise AllCandidatesFailed(task, attempts, last_error)

    def stream(self, task: Task, request: LLMRequest, ctx: CallContext,
               *, validator: Validator | None = None) -> OrchestratedStream:
        return OrchestratedStream(self, task, request, ctx, validator)

    # ------------------------------------------------------------ planning
    def _plan(self, task: Task, route: RouteConfig, request: LLMRequest, ctx: CallContext,
              group: UUID) -> tuple[list[_Candidate], list[SkipReason]]:
        primary_tier = self.config.models[route.primary].quality_tier
        candidates: list[_Candidate] = []
        skipped: list[SkipReason] = []
        for key in route.candidates:
            model = self.config.models[key]
            pcfg = self.config.providers[model.provider]
            provider = self.providers.get(model.provider)
            reason = None
            if not pcfg.enabled or provider is None:
                reason = "provider.not_configured"
            elif request.json_schema is not None and not model.supports_structured:
                reason = "model.no_structured_output"
            elif not route.allow_downgrade and model.quality_tier < primary_tier:
                reason = f"routing.downgrade_not_allowed (tier {model.quality_tier} < {primary_tier})"
            if reason:
                skipped.append(SkipReason(key, reason))
                self._record_skip(task, None, request, ctx, group, reason, key != route.primary,
                                  model_key=key, model=model)
                continue
            candidates.append(_Candidate(key, model, pcfg, provider))  # type: ignore[arg-type]
        return candidates, skipped

    def _late_skip_reason(self, cand: _Candidate, request: LLMRequest, ctx: CallContext) -> str | None:
        """Checks that can change during a run (observed tier, cooldowns, quotas)."""
        reason = ineligibility_reason(provider=cand.model.provider, provider_cfg=cand.provider_cfg,
                                      effective_tier=self.effective_tier(cand.model.provider),
                                      content_class=request.content_class,
                                      consented_providers=ctx.consented_providers)
        if reason:
            return reason
        until = self._cooldown_until.get(cand.key)
        if until is not None and self._clock() < until:
            return "provider.quota_cooldown"
        for limit, kwargs in ((cand.model.daily_request_limit, {"model_key": cand.key}),
                              (cand.provider_cfg.daily_request_limit, {"provider": cand.model.provider})):
            if limit is not None and self.ledger.requests_today(**kwargs) >= limit:
                return "quota.daily_request_limit_reached"
        return None

    # ------------------------------------------------------------ budget & cost
    def _estimate_cost(self, model: ModelConfig, request: LLMRequest, max_out: int) -> float:
        chars = len(request.system) + sum(len(m.text) for m in request.messages)
        if request.json_schema:
            chars += len(json.dumps(request.json_schema))
        est_in = chars / 2  # conservative: Indic scripts tokenize densely
        return (est_in * model.price_in_per_mtok + max_out * model.price_out_per_mtok) / 1_000_000

    def _check_budget(self, ctx: CallContext, cand: _Candidate, request: LLMRequest,
                      route: RouteConfig) -> list[str]:
        b = self.config.budget
        est = self._estimate_cost(cand.model, request, self._max_tokens(route, request))
        warnings = []
        for scope, spent, limit in (("global", self.ledger.spend_today(), b.daily_usd_global),
                                    ("workspace", self.ledger.spend_today(ctx.workspace_id),
                                     b.daily_usd_per_workspace)):
            if spent + est > limit:
                raise BudgetExceeded(scope, spent, limit)
            if spent + est >= limit * b.warn_fraction:
                warnings.append(f"{scope} daily budget {int(b.warn_fraction * 100)}% reached")
                log.warning("llm_budget_warning", extra={"scope": scope, "spent_usd": round(spent, 4),
                                                         "limit_usd": limit})
        return warnings

    @staticmethod
    def _cost(model: ModelConfig, usage: Usage) -> tuple[float, str]:
        if usage.provider_cost_usd is not None:
            return usage.provider_cost_usd, "provider"
        est = (usage.input_tokens * model.price_in_per_mtok
               + usage.billable_output_tokens * model.price_out_per_mtok) / 1_000_000
        return est, "estimate"

    # ------------------------------------------------------------ retry & quota
    def _backoff(self, attempt_no: int, retry_after: float | None) -> float | None:
        r = self.config.retry
        if retry_after is not None:
            return None if retry_after > r.max_retry_after_seconds else retry_after
        base = min(r.max_delay_seconds, r.base_delay_seconds * 2 ** (attempt_no - 1))
        return base * (0.5 + 0.5 * self._rng())  # equal jitter

    def _cooldown(self, key: str, seconds: float | None) -> None:
        self._cooldown_until[key] = self._clock() + (seconds if seconds is not None else 3600.0)

    def _on_quota_exhausted(self, cand: _Candidate, e: QuotaExhausted) -> None:
        self._cooldown(cand.key, e.retry_after)
        if e.free_tier and cand.model.provider not in self._observed_free:
            self._observed_free.add(cand.model.provider)
            if cand.provider_cfg.account_tier != "free":
                log.warning("llm_provider_tier_mismatch", extra={"provider": cand.model.provider,
                                                                 "configured": cand.provider_cfg.account_tier,
                                                                 "observed": "free"})

    # ------------------------------------------------------------ validation
    @staticmethod
    def _validate(resp: ProviderResponse, validator: Validator | None) -> Any:
        if resp.finish_reason == "max_tokens":
            raise OutputInvalid("output was truncated at the token limit")
        text = resp.text
        m = _FENCE.match(text)
        if m:
            text = m.group(1)
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as e:
            raise OutputInvalid(f"not valid JSON: {e.msg} at position {e.pos}") from None
        if validator is None:
            return obj
        try:
            return validator(obj)
        except Exception as e:  # pydantic ValidationError, ValueError, ...
            raise OutputInvalid(_safe_validation_message(e)) from None

    @staticmethod
    def _repair_request(original: LLMRequest, bad_output: str, problem: str) -> LLMRequest:
        return LLMRequest(
            system=original.system,
            messages=(*original.messages,
                      Message(Role.ASSISTANT, bad_output),
                      Message(Role.USER, "Your previous reply did not satisfy the required output format. "
                                         f"Problems: {problem}. Reply again with only the corrected JSON.")),
            content_class=original.content_class, json_schema=original.json_schema,
            max_output_tokens=original.max_output_tokens, temperature=original.temperature)

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _max_tokens(route: RouteConfig, request: LLMRequest) -> int:
        return request.max_output_tokens or route.max_output_tokens

    @staticmethod
    def _temperature(route: RouteConfig, request: LLMRequest) -> float | None:
        return request.temperature if request.temperature is not None else route.temperature

    def _ms(self, t0: float) -> int:
        return int((self._clock() - t0) * 1000)

    def _record(self, task: Task, cand: _Candidate, request: LLMRequest, ctx: CallContext, group: UUID,
                attempt_no: int, is_fallback: bool, status: str, *, resp: ProviderResponse | None = None,
                latency: int | None = None, cost: float = 0.0, cost_source: str = "none",
                error_code: str | None = None, error_detail: str | None = None, http_status: int | None = None,
                streamed: bool = False) -> AttemptRecord:
        usage = resp.usage if resp else Usage()
        self.ledger.record(
            call_group_id=group, workspace_id=ctx.workspace_id, project_id=ctx.project_id, task=task.value,
            provider=cand.model.provider, model_key=cand.key, requested_model=cand.model.name,
            served_model=resp.served_model if resp else None,
            account_tier=self.effective_tier(cand.model.provider), content_class=request.content_class.value,
            attempt_no=attempt_no, is_fallback=is_fallback, streamed=streamed, status=status,
            error_code=error_code, error_detail=error_detail, http_status=http_status, latency_ms=latency,
            input_tokens=usage.input_tokens, output_tokens=usage.output_tokens,
            reasoning_tokens=usage.reasoning_tokens, cost_usd=cost, cost_source=cost_source,
            provider_request_id=resp.provider_request_id if resp else None)
        log.info("llm_attempt", extra={"task": task.value, "model_key": cand.key, "status": status,
                                       "attempt": attempt_no, "latency_ms": latency, "error_code": error_code,
                                       "input_tokens": usage.input_tokens,
                                       "output_tokens": usage.billable_output_tokens,
                                       "cost_usd": round(cost, 6)})
        return AttemptRecord(cand.key, cand.model.provider, attempt_no, is_fallback, status, error_code, latency)

    def _record_failure(self, task, cand, request, ctx, group, attempt_no, is_fallback, e: ProviderError,
                        latency, streamed: bool = False) -> AttemptRecord:
        return self._record(task, cand, request, ctx, group, attempt_no, is_fallback, "failed", latency=latency,
                            error_code=e.code, error_detail=str(e)[:300], http_status=e.http_status,
                            streamed=streamed)

    def _record_skip(self, task: Task, cand: _Candidate | None, request: LLMRequest, ctx: CallContext,
                     group: UUID, reason: str, is_fallback: bool, *, model_key: str | None = None,
                     model: ModelConfig | None = None) -> None:
        model = model or (cand.model if cand else None)
        key = model_key or (cand.key if cand else "?")
        assert model is not None
        self.ledger.record(
            call_group_id=group, workspace_id=ctx.workspace_id, project_id=ctx.project_id, task=task.value,
            provider=model.provider, model_key=key, requested_model=model.name, served_model=None,
            account_tier=self.effective_tier(model.provider), content_class=request.content_class.value,
            attempt_no=0, is_fallback=is_fallback, status="skipped", error_code=reason.split(" ")[0],
            error_detail=reason[:300])


def _safe_validation_message(e: Exception) -> str:
    """Summarize validation errors without echoing values (which may contain story text)."""
    errors = getattr(e, "errors", None)
    if callable(errors):
        try:
            return "; ".join(f"{'.'.join(map(str, x.get('loc', ())))}: {x.get('msg')}" for x in errors()[:10])
        except Exception:
            pass
    return type(e).__name__


class OrchestratedStream:
    """Iterate to receive text deltas; ``result`` is available once iteration completes.

    Fallback happens only before the first delta is emitted. After output has begun,
    a failure raises StreamInterrupted: we never splice output from two models.
    """

    def __init__(self, orch: LLMOrchestrator, task: Task, request: LLMRequest, ctx: CallContext,
                 validator: Validator | None):
        self._o, self._task, self._req, self._ctx, self._validator = orch, task, request, ctx, validator
        self.result: LLMResult | None = None

    def __iter__(self) -> Iterator[str]:
        o, task, request, ctx = self._o, self._task, self._req, self._ctx
        route = o.config.routes[task]
        group = uuid7()
        attempts: list[AttemptRecord] = []
        candidates, skipped = o._plan(task, route, request, ctx, group)
        last_error: Exception | None = None
        for idx, cand in enumerate(candidates):
            if not cand.model.supports_streaming:
                skipped.append(SkipReason(cand.key, "model.no_streaming"))
                continue
            reason = o._late_skip_reason(cand, request, ctx)
            if reason:
                skipped.append(SkipReason(cand.key, reason))
                o._record_skip(task, cand, request, ctx, group, reason, idx > 0)
                continue
            for attempt_no in range(1, route.max_attempts_per_model + 1):
                warnings = o._check_budget(ctx, cand, request, route)
                t0 = o._clock()
                started = False
                final: ProviderResponse | None = None
                try:
                    for ev in cand.provider.stream(request, model=cand.model.name,
                                                   max_output_tokens=o._max_tokens(route, request),
                                                   temperature=o._temperature(route, request)):
                        if ev.delta:
                            started = True
                            yield ev.delta
                        if ev.final is not None:
                            final = ev.final
                except ProviderError as e:
                    last_error = e
                    attempts.append(o._record_failure(task, cand, request, ctx, group, attempt_no, idx > 0, e,
                                                      o._ms(t0), streamed=True))
                    if started:
                        raise StreamInterrupted(f"stream from {cand.key} failed after output began") from e
                    if not e.fallback_ok:
                        raise GenerationStopped(e, attempts) from e
                    if isinstance(e, QuotaExhausted):
                        o._on_quota_exhausted(cand, e)
                        break
                    if e.retryable and attempt_no < route.max_attempts_per_model:
                        delay = o._backoff(attempt_no, e.retry_after)
                        if delay is None:
                            o._cooldown(cand.key, e.retry_after)
                            break
                        o._sleep(delay)
                        continue
                    break
                assert final is not None
                latency = o._ms(t0)
                cost, src = o._cost(cand.model, final.usage)
                parsed = None
                status = "succeeded"
                if request.json_schema is not None or self._validator is not None:
                    try:
                        parsed = o._validate(final, self._validator)
                    except OutputInvalid as inv:
                        status = "invalid_output"
                        attempts.append(o._record(task, cand, request, ctx, group, attempt_no, idx > 0, status,
                                                  resp=final, latency=latency, cost=cost, cost_source=src,
                                                  error_code=OutputInvalid.code, error_detail=str(inv)[:300],
                                                  streamed=True))
                        raise StreamInterrupted(f"streamed output failed validation: {inv}") from inv
                attempts.append(o._record(task, cand, request, ctx, group, attempt_no, idx > 0, status,
                                          resp=final, latency=latency, cost=cost, cost_source=src, streamed=True))
                fb = idx > 0
                self.result = LLMResult(task=task, text=final.text, parsed=parsed, provider=cand.provider.name,
                                        model_key=cand.key, requested_model=cand.model.name,
                                        served_model=final.served_model, usage=final.usage, cost_usd=cost,
                                        cost_source=src, latency_ms=latency, call_group_id=group,
                                        fallback_used=fb, attempts=attempts, skipped=skipped,
                                        warnings=warnings + ([f"fallback used: {route.primary} -> {cand.key}"]
                                                             if fb else []))
                return
        if not attempts:
            raise NoEligibleModel(task, skipped)
        raise AllCandidatesFailed(task, attempts, last_error)
