"""Live provider checks. Opt-in: set FV_RUN_LIVE_LLM=1. Uses synthetic text only.

These make real (cheap) API calls and are excluded from the default test run.
"""

from __future__ import annotations

import os

import pytest

from framevault.ai.config import load_llm_config
from framevault.ai.errors import NoEligibleModel
from framevault.ai.factory import build_providers
from framevault.ai.ledger import UsageLedger
from framevault.ai.orchestrator import LLMOrchestrator
from framevault.ai.types import CallContext, ContentClass, LLMRequest, Message, Role, Task
from framevault.core.config import get_settings
from framevault.core.ids import uuid7
from framevault.db import get_sessionmaker

pytestmark = pytest.mark.skipif(os.environ.get("FV_RUN_LIVE_LLM") != "1", reason="live LLM tests are opt-in")


@pytest.fixture
def live_orch() -> LLMOrchestrator:
    settings = get_settings()
    cfg = load_llm_config(settings.llm_config_path)
    providers = build_providers(cfg, settings)
    if not providers:
        pytest.skip("no provider API keys configured")
    return LLMOrchestrator(cfg, providers, UsageLedger(get_sessionmaker()))


def test_live_health_check_with_synthetic_text(live_orch):
    r = live_orch.run(Task.HEALTH_CHECK, LLMRequest(
        system="You are a connectivity check.",
        messages=(Message(Role.USER, 'Return JSON {"status": "ok"}.'),),
        content_class=ContentClass.NON_CONFIDENTIAL,
        json_schema={"type": "object", "properties": {"status": {"type": "string"}}, "required": ["status"]},
        max_output_tokens=1024), CallContext(workspace_id=uuid7()))
    print(f"\nlive: provider={r.provider} requested={r.requested_model} served={r.served_model} "
          f"latency={r.latency_ms}ms tokens_in={r.usage.input_tokens} out={r.usage.output_tokens} "
          f"reasoning={r.usage.reasoning_tokens} cost=${r.cost_usd:.6f} ({r.cost_source}) "
          f"attempts={[(a.model_key, a.status, a.error_code) for a in r.attempts]}")
    assert r.parsed["status"].lower() == "ok"


def test_live_confidential_story_is_not_sent_to_free_tier(live_orch):
    """With the current free-tier Gemini key and no OpenRouter key, a confidential
    story task must be refused before any network call."""
    if "openrouter" in live_orch.providers or live_orch.effective_tier("gemini") != "free":
        pytest.skip("only meaningful for free-tier Gemini without OpenRouter")
    with pytest.raises(NoEligibleModel) as ei:
        live_orch.run(Task.STORY_BIBLE, LLMRequest(
            system="Extract characters.", messages=(Message(Role.USER, "A synthetic stand-in story."),),
            content_class=ContentClass.CONFIDENTIAL_STORY), CallContext(workspace_id=uuid7()))
    reasons = {s.model_key: s.reason for s in ei.value.skipped}
    assert reasons["gemini/gemini-4-neon"].startswith("policy.terms_not_appropriate")
    assert reasons["openrouter/google/gemini-4-neon"] == "provider.not_configured"
