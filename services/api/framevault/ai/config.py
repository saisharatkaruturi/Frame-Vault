"""Typed, validated LLM routing configuration loaded from TOML."""

from __future__ import annotations

import tomllib
from datetime import date
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from framevault.ai.types import Task

Tier = Literal["free", "paid"]
YesNo = Literal["yes", "no", "unknown"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DataPolicy(_Strict):
    trains_on_inputs: YesNo = "unknown"
    human_review: YesNo = "unknown"
    retention: str = "unknown"
    source: str | None = None
    reviewed: date | None = None

    @property
    def appropriate_for_confidential(self) -> bool:
        return self.trains_on_inputs == "no" and self.human_review == "no"


class ProviderConfig(_Strict):
    enabled: bool = True
    api_key_setting: str
    base_url: str
    account_tier: Tier
    timeout_seconds: float = Field(default=120, gt=0)
    data_policy: dict[Tier, DataPolicy] = Field(default_factory=dict)
    options: dict[str, Any] = Field(default_factory=dict)
    daily_request_limit: int | None = Field(default=None, ge=1)


class ModelConfig(_Strict):
    provider: str
    name: str
    quality_tier: int = Field(ge=1, le=3)
    price_in_per_mtok: float = Field(ge=0)
    price_out_per_mtok: float = Field(ge=0)
    price_source: str = "unknown"
    supports_structured: bool = True
    supports_streaming: bool = True
    daily_request_limit: int | None = Field(default=None, ge=1)


class RouteConfig(_Strict):
    primary: str
    fallbacks: list[str] = Field(default_factory=list)
    allow_downgrade: bool = True
    max_output_tokens: int = Field(default=8192, ge=1)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_attempts_per_model: int = Field(default=3, ge=1, le=10)
    max_repairs: int = Field(default=1, ge=0, le=3)
    status: Literal["provisional", "evaluated"] = "provisional"

    @property
    def candidates(self) -> list[str]:
        return list(dict.fromkeys([self.primary, *self.fallbacks]))


class RetryConfig(_Strict):
    base_delay_seconds: float = Field(default=1.0, ge=0)
    max_delay_seconds: float = Field(default=30.0, ge=0)
    max_retry_after_seconds: float = Field(default=60.0, ge=0)


class BudgetConfig(_Strict):
    daily_usd_global: float = Field(gt=0)
    daily_usd_per_workspace: float = Field(gt=0)
    warn_fraction: float = Field(default=0.8, gt=0, le=1)


class LLMConfig(_Strict):
    budget: BudgetConfig
    retry: RetryConfig = Field(default_factory=RetryConfig)
    providers: dict[str, ProviderConfig]
    models: dict[str, ModelConfig]
    routes: dict[Task, RouteConfig]

    @model_validator(mode="after")
    def _references(self) -> LLMConfig:
        for key, m in self.models.items():
            if m.provider not in self.providers:
                raise ValueError(f"model {key!r} references unknown provider {m.provider!r}")
            if not key.startswith(f"{m.provider}/"):
                raise ValueError(f"model key {key!r} must start with '{m.provider}/'")
        for task, r in self.routes.items():
            for key in r.candidates:
                if key not in self.models:
                    raise ValueError(f"route {task} references unknown model {key!r}")
        missing = [t for t in Task if t not in self.routes]
        if missing:
            raise ValueError(f"no route configured for tasks: {', '.join(missing)}")
        return self


def load_llm_config(path: str | Path) -> LLMConfig:
    with open(path, "rb") as f:
        return LLMConfig.model_validate(tomllib.load(f))
