"""Orchestrator behaviour with scripted fake providers and the real Postgres ledger."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from pydantic import BaseModel
from sqlalchemy import select, text

from framevault.ai.config import LLMConfig, load_llm_config
from framevault.ai.errors import (
    AllCandidatesFailed,
    BudgetExceeded,
    ContentBlocked,
    NoEligibleModel,
    ProviderUnavailable,
    QuotaExhausted,
    RateLimited,
    StreamInterrupted,
)
from framevault.ai.ledger import UsageLedger
from framevault.ai.models import LLMCall
from framevault.ai.orchestrator import LLMOrchestrator
from framevault.ai.providers.base import LLMProvider
from framevault.ai.types import (
    CallContext,
    ContentClass,
    LLMRequest,
    Message,
    ProviderResponse,
    Role,
    StreamEvent,
    Task,
    Usage,
)
from framevault.core.config import get_settings
from framevault.core.ids import uuid7
from framevault.db import get_sessionmaker

SECRET_STORY = "Ravi hides the stolen idol under the temple tank."  # must never reach the ledger


def ok(text_: str = '{"name": "Ravi"}', *, served: str | None = None, cost: float | None = None,
       finish: str = "stop") -> ProviderResponse:
    return ProviderResponse(text=text_, finish_reason=finish, served_model=served, provider_request_id="rid",
                            usage=Usage(input_tokens=1000, output_tokens=200, reasoning_tokens=300,
                                        total_tokens=1500, provider_cost_usd=cost))


class FakeProvider(LLMProvider):
    def __init__(self, name: str, *script):
        self.name = name
        self.script = list(script)
        self.calls: list[tuple[str, LLMRequest]] = []

    def _next(self):
        return self.script.pop(0) if self.script else ok()

    def generate(self, request, *, model, max_output_tokens, temperature):
        self.calls.append((model, request))
        item = self._next()
        if isinstance(item, Exception):
            raise item
        return item

    def stream(self, request, *, model, max_output_tokens, temperature) -> Iterator[StreamEvent]:
        self.calls.append((model, request))
        item = self._next()
        if isinstance(item, Exception):
            raise item
        deltas, then = item if isinstance(item, tuple) else (item, None)
        for d in deltas:
            yield StreamEvent(delta=d)
        if then is not None:
            raise then
        yield StreamEvent(final=ProviderResponse(text="".join(deltas), finish_reason="stop", served_model="s",
                                                 usage=Usage(input_tokens=10, output_tokens=len(deltas))))


GOOD = {"trains_on_inputs": "no", "human_review": "no"}
BAD = {"trains_on_inputs": "yes", "human_review": "yes"}


def make_config(**route_overrides) -> LLMConfig:
    def prov(tier, policy):
        return {"api_key_setting": "x", "base_url": "http://x", "account_tier": tier, "data_policy": {tier: policy}}

    def model(p, tier=3):
        return {"provider": p, "name": f"{p}-model-t{tier}", "quality_tier": tier,
                "price_in_per_mtok": 1.0, "price_out_per_mtok": 2.0}

    routes = {t.value: {"primary": "alpha/top", "fallbacks": ["beta/top"]} for t in Task}
    routes["scene_generation"] = {"primary": "alpha/top", "fallbacks": ["beta/mid", "beta/top"],
                                  "allow_downgrade": False}
    routes.update(route_overrides)
    return LLMConfig.model_validate({
        "budget": {"daily_usd_global": 100.0, "daily_usd_per_workspace": 50.0, "warn_fraction": 0.8},
        "retry": {"base_delay_seconds": 1.0, "max_delay_seconds": 8.0, "max_retry_after_seconds": 60.0},
        "providers": {"alpha": prov("paid", GOOD), "beta": prov("paid", GOOD),
                      "freebie": prov("free", BAD), "freeok": prov("free", GOOD)},
        "models": {"alpha/top": model("alpha"), "beta/top": model("beta"), "beta/mid": model("beta", 2),
                   "freebie/top": model("freebie"), "freeok/top": model("freeok")},
        "routes": routes,
    })


class Harness:
    def __init__(self, config: LLMConfig, **providers: FakeProvider):
        self.sleeps: list[float] = []
        self.now = [1000.0]
        self.orch = LLMOrchestrator(config, providers, UsageLedger(get_sessionmaker()),
                                    sleep=self.sleeps.append, rng=lambda: 1.0, clock=lambda: self.now[0])
        self.ctx = CallContext(workspace_id=uuid7(), project_id=None)


def req(content=ContentClass.CONFIDENTIAL_STORY, schema=True) -> LLMRequest:
    return LLMRequest(system="Extract characters.", messages=(Message(Role.USER, SECRET_STORY),),
                      content_class=content, json_schema={"type": "object"} if schema else None)


def ledger_rows(db) -> list[LLMCall]:
    return list(db.scalars(select(LLMCall).order_by(LLMCall.id)))


class Character(BaseModel):
    name: str


# ------------------------------------------------------------------ routing & recording

def test_routes_to_primary_and_records_everything(db):
    alpha = FakeProvider("alpha", ok(served="alpha-model-t3-0101"))
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx, validator=Character.model_validate)
    assert r.parsed == Character(name="Ravi") and r.provider == "alpha" and not r.fallback_used
    assert r.requested_model == "alpha-model-t3" and r.served_model == "alpha-model-t3-0101"
    # cost estimate: 1000 in * $1/M + (200+300) out * $2/M
    assert r.cost_source == "estimate" and r.cost_usd == pytest.approx(0.002)
    [row] = ledger_rows(db)
    assert (row.task, row.provider, row.model_key, row.status) == ("story_bible", "alpha", "alpha/top", "succeeded")
    assert (row.input_tokens, row.output_tokens, row.reasoning_tokens) == (1000, 200, 300)
    assert row.served_model == "alpha-model-t3-0101" and row.latency_ms is not None
    assert float(row.cost_usd) == pytest.approx(0.002) and row.call_group_id == r.call_group_id


def test_provider_reported_cost_preferred(db):
    h = Harness(make_config(), alpha=FakeProvider("alpha", ok(cost=0.0042)), beta=FakeProvider("beta"))
    r = h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert r.cost_source == "provider" and r.cost_usd == pytest.approx(0.0042)


def test_ledger_never_contains_story_content(db):
    alpha = FakeProvider("alpha", ProviderUnavailable("boom"), ok())
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    dump = str(db.execute(text("SELECT * FROM llm_calls")).all())
    assert "temple tank" not in dump and "Ravi" not in dump


# ------------------------------------------------------------------ retry & fallback

def test_retries_with_exponential_backoff_then_succeeds(db):
    alpha = FakeProvider("alpha", ProviderUnavailable("503"), RateLimited("429"), ok())
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert r.provider == "alpha" and len(alpha.calls) == 3
    assert h.sleeps == [1.0, 2.0]  # base * 2**(n-1), rng fixed at 1.0
    assert [x.status for x in ledger_rows(db)] == ["failed", "failed", "succeeded"]


def test_honors_short_retry_after(db):
    alpha = FakeProvider("alpha", RateLimited("429", retry_after=7.0), ok())
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert h.sleeps == [7.0]


def test_long_retry_after_falls_back_immediately_and_cools_down(db):
    alpha = FakeProvider("alpha", RateLimited("429", retry_after=3600.0))
    beta = FakeProvider("beta", ok(), ok())
    h = Harness(make_config(), alpha=alpha, beta=beta)
    r = h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert r.provider == "beta" and h.sleeps == [] and r.fallback_used
    r2 = h.orch.run(Task.SUMMARY, req(), h.ctx)  # alpha still cooling down
    assert r2.provider == "beta" and len(alpha.calls) == 1
    assert any(s.reason == "provider.quota_cooldown" for s in r2.skipped)


def test_fallback_preserves_generation_context(db):
    alpha = FakeProvider("alpha", *[ProviderUnavailable("x")] * 3)
    beta = FakeProvider("beta", ok())
    h = Harness(make_config(), alpha=alpha, beta=beta)
    original = req()
    r = h.orch.run(Task.STORY_BIBLE, original, h.ctx)
    assert r.provider == "beta" and r.fallback_used
    assert "fallback used: alpha/top -> beta/top" in r.warnings
    assert beta.calls[0][1] == original  # identical system, messages, schema, content class
    rows = ledger_rows(db)
    assert [(x.provider, x.status, x.is_fallback) for x in rows] == [
        ("alpha", "failed", False)] * 3 + [("beta", "succeeded", True)]


def test_app_keeps_working_when_a_provider_is_not_configured(db):
    beta = FakeProvider("beta", ok())
    h = Harness(make_config(), beta=beta)  # alpha missing entirely (e.g. no API key)
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert r.provider == "beta"
    assert any(s.model_key == "alpha/top" and s.reason == "provider.not_configured" for s in r.skipped)


def test_all_candidates_failing_raises_with_attempt_history(db):
    h = Harness(make_config(), alpha=FakeProvider("alpha", *[ProviderUnavailable("x")] * 3),
                beta=FakeProvider("beta", *[ProviderUnavailable("y")] * 3))
    with pytest.raises(AllCandidatesFailed) as ei:
        h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert len(ei.value.attempts) == 6


def test_content_blocked_stops_without_fallback(db):
    beta = FakeProvider("beta", ok())
    h = Harness(make_config(), alpha=FakeProvider("alpha", ContentBlocked("SAFETY")), beta=beta)
    with pytest.raises(Exception) as ei:
        h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert ei.value.code == "llm.stopped" and beta.calls == []


# ------------------------------------------------------------------ no silent downgrade

def test_final_generation_never_falls_back_to_weaker_model(db):
    alpha = FakeProvider("alpha", *[ProviderUnavailable("x")] * 3)
    beta = FakeProvider("beta", ok())
    h = Harness(make_config(), alpha=alpha, beta=beta)
    r = h.orch.run(Task.SCENE_GENERATION, req(schema=False), h.ctx)
    assert r.model_key == "beta/top"  # equal tier used...
    assert [m for m, _ in beta.calls] == ["beta-model-t3"]  # ...and the tier-2 model never called
    assert any(s.model_key == "beta/mid" and s.reason.startswith("routing.downgrade_not_allowed")
               for s in r.skipped)


def test_final_generation_fails_rather_than_downgrade(db):
    cfg = make_config(scene_generation={"primary": "alpha/top", "fallbacks": ["beta/mid"],
                                        "allow_downgrade": False})
    beta = FakeProvider("beta", ok())
    h = Harness(cfg, alpha=FakeProvider("alpha", *[ProviderUnavailable("x")] * 3), beta=beta)
    with pytest.raises(AllCandidatesFailed):
        h.orch.run(Task.SCENE_GENERATION, req(schema=False), h.ctx)
    assert beta.calls == []


def test_downgrade_allowed_where_configured_is_visible(db):
    cfg = make_config(summary={"primary": "alpha/top", "fallbacks": ["beta/mid"]})
    h = Harness(cfg, alpha=FakeProvider("alpha", *[ProviderUnavailable("x")] * 3), beta=FakeProvider("beta", ok()))
    r = h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert r.model_key == "beta/mid" and r.fallback_used and r.warnings


# ------------------------------------------------------------------ data-use policy

def test_confidential_story_never_sent_to_free_tier_with_bad_terms(db):
    cfg = make_config(story_bible={"primary": "freebie/top", "fallbacks": ["alpha/top"]})
    freebie, alpha = FakeProvider("freebie", ok()), FakeProvider("alpha", ok())
    h = Harness(cfg, freebie=freebie, alpha=alpha, beta=FakeProvider("beta"))
    h.ctx.consented_providers = frozenset({"freebie"})  # consent cannot override bad terms
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert freebie.calls == [] and r.provider == "alpha"
    assert any(s.reason.startswith("policy.terms_not_appropriate") for s in r.skipped)
    assert db.scalar(select(LLMCall.status).where(LLMCall.provider == "freebie")) == "skipped"


def test_non_confidential_content_may_use_free_tier(db):
    cfg = make_config(health_check={"primary": "freebie/top", "fallbacks": []})
    freebie = FakeProvider("freebie", ok("pong"))
    h = Harness(cfg, freebie=freebie, alpha=FakeProvider("alpha"), beta=FakeProvider("beta"))
    r = h.orch.run(Task.HEALTH_CHECK, req(ContentClass.NON_CONFIDENTIAL, schema=False), h.ctx)
    assert r.text == "pong" and r.provider == "freebie"


def test_free_tier_with_good_terms_requires_explicit_consent(db):
    cfg = make_config(story_bible={"primary": "freeok/top", "fallbacks": []})
    freeok = FakeProvider("freeok", ok())
    h = Harness(cfg, freeok=freeok, alpha=FakeProvider("alpha"), beta=FakeProvider("beta"))
    with pytest.raises(NoEligibleModel) as ei:
        h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert ei.value.skipped[0].reason == "policy.free_tier_requires_consent" and freeok.calls == []
    h.ctx.consented_providers = frozenset({"freeok"})
    assert h.orch.run(Task.STORY_BIBLE, req(), h.ctx).provider == "freeok"


def test_observed_free_tier_overrides_paid_configuration(db):
    """Config says alpha is paid, but alpha reports a free-tier quota error: from then on
    confidential content must not go to alpha even if its quota recovers."""
    cfg = make_config()
    cfg.providers["alpha"].data_policy["free"] = cfg.providers["freebie"].data_policy["free"]
    alpha = FakeProvider("alpha", QuotaExhausted("free tier daily", free_tier=True, retry_after=5.0), ok())
    beta = FakeProvider("beta", ok(), ok())
    h = Harness(cfg, alpha=alpha, beta=beta)
    assert h.orch.run(Task.STORY_BIBLE, req(), h.ctx).provider == "beta"
    assert h.orch.effective_tier("alpha") == "free"
    h.now[0] += 10_000  # cooldown over
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert r.provider == "beta" and len(alpha.calls) == 1
    assert any(s.reason.startswith("policy.terms_not_appropriate") for s in r.skipped)


# ------------------------------------------------------------------ budgets & quotas

def test_budget_exceeded_blocks_call_before_spending(db):
    h = Harness(make_config(), alpha=FakeProvider("alpha"), beta=FakeProvider("beta"))
    h.orch.ledger.record(call_group_id=uuid7(), workspace_id=h.ctx.workspace_id, project_id=None,
                         task="summary", provider="alpha", model_key="alpha/top", requested_model="m",
                         account_tier="paid", content_class="confidential_story", status="succeeded",
                         cost_usd=49.99)
    with pytest.raises(BudgetExceeded) as ei:
        h.orch.run(Task.STORY_BIBLE, req(), h.ctx)
    assert ei.value.scope == "workspace" and h.orch.providers["alpha"].calls == []


def test_budget_warning_at_threshold(db):
    h = Harness(make_config(), alpha=FakeProvider("alpha", ok()), beta=FakeProvider("beta"))
    h.orch.ledger.record(call_group_id=uuid7(), workspace_id=h.ctx.workspace_id, project_id=None,
                         task="summary", provider="alpha", model_key="alpha/top", requested_model="m",
                         account_tier="paid", content_class="confidential_story", status="succeeded",
                         cost_usd=41.0)
    r = h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert any("workspace daily budget 80% reached" in w for w in r.warnings)


def test_daily_request_limit_skips_model(db):
    cfg = make_config()
    cfg.models["alpha/top"].daily_request_limit = 1
    alpha, beta = FakeProvider("alpha", ok()), FakeProvider("beta", ok())
    h = Harness(cfg, alpha=alpha, beta=beta)
    assert h.orch.run(Task.SUMMARY, req(), h.ctx).provider == "alpha"
    r = h.orch.run(Task.SUMMARY, req(), h.ctx)
    assert r.provider == "beta" and any(s.reason == "quota.daily_request_limit_reached" for s in r.skipped)


# ------------------------------------------------------------------ structured output

def test_invalid_output_is_repaired_once(db):
    alpha = FakeProvider("alpha", ok("not json at all"), ok('{"name": "Ravi"}'))
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx, validator=Character.model_validate)
    assert r.parsed.name == "Ravi" and len(alpha.calls) == 2
    repair = alpha.calls[1][1]
    assert repair.messages[:1] == req().messages  # original context kept
    assert repair.messages[1] == Message(Role.ASSISTANT, "not json at all")
    assert "not valid JSON" in repair.messages[2].text
    assert [x.status for x in ledger_rows(db)] == ["invalid_output", "succeeded"]


def test_schema_violation_message_does_not_echo_values(db):
    alpha = FakeProvider("alpha", ok('{"name": 123456789}'), ok('{"name": 987654321}'))
    beta = FakeProvider("beta", ok('{"name": "Ravi"}'))
    h = Harness(make_config(), alpha=alpha, beta=beta)
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx, validator=Character.model_validate)
    assert r.provider == "beta"  # repair failed -> next candidate
    repair_note = alpha.calls[1][1].messages[-1].text
    assert "name" in repair_note and "123456789" not in repair_note


def test_truncated_output_rejected(db):
    alpha = FakeProvider("alpha", ok('{"name": "Ra', finish="max_tokens"), ok())
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    r = h.orch.run(Task.STORY_BIBLE, req(), h.ctx, validator=Character.model_validate)
    assert r.parsed.name == "Ravi" and "truncated" in alpha.calls[1][1].messages[-1].text


def test_code_fenced_json_accepted(db):
    h = Harness(make_config(), alpha=FakeProvider("alpha", ok('```json\n{"name": "Ravi"}\n```')),
                beta=FakeProvider("beta"))
    assert h.orch.run(Task.STORY_BIBLE, req(), h.ctx).parsed == {"name": "Ravi"}


# ------------------------------------------------------------------ streaming

def test_streaming_yields_deltas_and_records(db):
    alpha = FakeProvider("alpha", ["INT. ", "TEMPLE", " - NIGHT"])
    h = Harness(make_config(), alpha=alpha, beta=FakeProvider("beta"))
    s = h.orch.stream(Task.SCENE_GENERATION, req(schema=False), h.ctx)
    assert "".join(s) == "INT. TEMPLE - NIGHT"
    assert s.result.text == "INT. TEMPLE - NIGHT" and s.result.provider == "alpha"
    rows = ledger_rows(db)
    [row] = [x for x in rows if x.status != "skipped"]
    assert row.streamed and row.status == "succeeded"
    # The tier-2 fallback is recorded as skipped (no silent downgrade), not called.
    assert [(x.model_key, x.error_code) for x in rows if x.status == "skipped"] == [
        ("beta/mid", "routing.downgrade_not_allowed")]


def test_streaming_falls_back_before_first_token(db):
    alpha = FakeProvider("alpha", *[ProviderUnavailable("x")] * 3)
    beta = FakeProvider("beta", ["EXT. FIELD"])
    h = Harness(make_config(), alpha=alpha, beta=beta)
    s = h.orch.stream(Task.SCENE_GENERATION, req(schema=False), h.ctx)
    assert list(s) == ["EXT. FIELD"] and s.result.fallback_used


def test_streaming_never_splices_models_after_output_began(db):
    alpha = FakeProvider("alpha", (["INT. "], ProviderUnavailable("dropped")))
    beta = FakeProvider("beta", ["SHOULD NOT APPEAR"])
    h = Harness(make_config(), alpha=alpha, beta=beta)
    out = []
    with pytest.raises(StreamInterrupted):
        for d in h.orch.stream(Task.SCENE_GENERATION, req(schema=False), h.ctx):
            out.append(d)
    assert out == ["INT. "] and beta.calls == []


# ------------------------------------------------------------------ real config file

def test_shipped_routing_config_is_valid_and_matches_d016():
    cfg = load_llm_config(get_settings().llm_config_path)
    for t in (Task.STORY_EXTRACTION, Task.ENTITY_RECOGNITION, Task.STORY_BIBLE, Task.SCENE_BREAKDOWN,
              Task.SUMMARY, Task.CONTINUITY_ANALYSIS):
        assert cfg.models[cfg.routes[t].primary].provider == "gemini", t
    for t in (Task.SCENE_GENERATION, Task.DIALOGUE_REFINEMENT, Task.SCREENPLAY_EVALUATION):
        r = cfg.routes[t]
        assert cfg.models[r.primary].provider == "openrouter", t
        assert r.allow_downgrade is False
        assert all(cfg.models[k].quality_tier >= cfg.models[r.primary].quality_tier for k in r.fallbacks), t
    # Every route has a cross-provider fallback so either provider can be down.
    for t, r in cfg.routes.items():
        assert len({cfg.models[k].provider for k in r.candidates}) == 2, t
    assert cfg.providers["gemini"].account_tier == "free"
    assert cfg.providers["openrouter"].options == {"data_collection": "deny", "zdr": True}


def test_config_rejects_unknown_model_reference():
    cfg = make_config().model_dump(mode="json")
    cfg["routes"]["summary"]["fallbacks"] = ["nope/missing"]
    with pytest.raises(ValueError, match="unknown model"):
        LLMConfig.model_validate(cfg)
