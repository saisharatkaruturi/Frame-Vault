from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Task(StrEnum):
    STORY_EXTRACTION = "story_extraction"
    ENTITY_RECOGNITION = "entity_recognition"
    STORY_BIBLE = "story_bible"
    SCENE_BREAKDOWN = "scene_breakdown"
    SUMMARY = "summary"
    CONTINUITY_ANALYSIS = "continuity_analysis"
    SCENE_GENERATION = "scene_generation"
    DIALOGUE_REFINEMENT = "dialogue_refinement"
    SCREENPLAY_EVALUATION = "screenplay_evaluation"
    HEALTH_CHECK = "health_check"


class ContentClass(StrEnum):
    """What kind of data a request carries; drives the data-use policy gate."""

    CONFIDENTIAL_STORY = "confidential_story"  # anything derived from a user's story or screenplay
    NON_CONFIDENTIAL = "non_confidential"      # synthetic fixtures, rights-cleared public material


class Role(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"


@dataclass(frozen=True)
class Message:
    role: Role
    text: str


@dataclass(frozen=True)
class LLMRequest:
    """Provider-neutral request. The same object is replayed on fallback, so
    generation context is preserved exactly when switching providers."""

    system: str
    messages: tuple[Message, ...]
    content_class: ContentClass
    json_schema: dict[str, Any] | None = None
    max_output_tokens: int | None = None   # None -> route default
    temperature: float | None = None       # None -> route default


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0          # visible output tokens
    reasoning_tokens: int = 0       # "thinking" tokens; billed as output by most providers
    total_tokens: int = 0
    provider_cost_usd: float | None = None  # actual cost reported by the provider, if any

    @property
    def billable_output_tokens(self) -> int:
        return self.output_tokens + self.reasoning_tokens


@dataclass
class ProviderResponse:
    text: str
    finish_reason: str              # normalized: stop | max_tokens | other
    usage: Usage
    served_model: str | None        # what the provider actually ran (may differ from requested)
    provider_request_id: str | None = None


@dataclass
class StreamEvent:
    delta: str = ""
    final: ProviderResponse | None = None


@dataclass
class CallContext:
    workspace_id: Any
    project_id: Any | None = None
    # Providers this project has explicit, recorded consent for (free-tier/unvetted use).
    consented_providers: frozenset[str] = field(default_factory=frozenset)
