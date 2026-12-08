"""Builds the process-wide orchestrator from settings + routing config."""

from __future__ import annotations

from functools import lru_cache

import httpx

from framevault.ai.config import LLMConfig, load_llm_config
from framevault.ai.ledger import UsageLedger
from framevault.ai.orchestrator import LLMOrchestrator
from framevault.ai.providers.base import LLMProvider
from framevault.ai.providers.gemini import GeminiProvider
from framevault.ai.providers.openrouter import OpenRouterProvider
from framevault.core.config import Settings, get_settings
from framevault.db import get_sessionmaker

_PROVIDER_CLASSES: dict[str, type[LLMProvider]] = {
    "gemini": GeminiProvider,
    "openrouter": OpenRouterProvider,
}


def build_providers(config: LLMConfig, settings: Settings, http: httpx.Client | None = None) -> dict[str, LLMProvider]:
    """Instantiate each enabled provider that has an API key. A provider without a key is
    simply absent; routing skips it and the application keeps working."""
    providers: dict[str, LLMProvider] = {}
    for name, pcfg in config.providers.items():
        cls = _PROVIDER_CLASSES.get(name)
        secret = getattr(settings, pcfg.api_key_setting, None)
        if not pcfg.enabled or cls is None or secret is None or not secret.get_secret_value():
            continue
        providers[name] = cls(api_key=secret.get_secret_value(), base_url=pcfg.base_url,
                              timeout_seconds=pcfg.timeout_seconds, http=http, **pcfg.options)
    return providers


@lru_cache
def get_orchestrator() -> LLMOrchestrator:
    settings = get_settings()
    config = load_llm_config(settings.llm_config_path)
    return LLMOrchestrator(config, build_providers(config, settings), UsageLedger(get_sessionmaker()))
