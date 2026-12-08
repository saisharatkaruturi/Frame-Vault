"""Normalized provider and orchestration errors."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class ProviderError(Exception):
    """An error from one provider call. Flags drive retry/fallback decisions."""

    code = "provider.error"
    retryable = False      # retry the same model?
    fallback_ok = True     # try the next candidate model?

    def __init__(self, message: str = "", *, http_status: int | None = None,
                 retry_after: float | None = None):
        super().__init__(message or self.code)
        self.http_status = http_status
        self.retry_after = retry_after


class RateLimited(ProviderError):
    code, retryable = "provider.rate_limited", True


class QuotaExhausted(ProviderError):
    """Provider-side quota used up (e.g. a daily free-tier limit). Do not retry."""

    code = "provider.quota_exhausted"

    def __init__(self, message: str = "", *, free_tier: bool = False, **kw: Any):
        super().__init__(message, **kw)
        self.free_tier = free_tier


class ProviderUnavailable(ProviderError):
    code, retryable = "provider.unavailable", True


class ProviderTimeout(ProviderError):
    code, retryable = "provider.timeout", True


class MalformedResponse(ProviderError):
    code, retryable = "provider.malformed_response", True


class ModelUnavailable(ProviderError):
    code = "provider.model_unavailable"


class AuthFailed(ProviderError):
    code = "provider.auth_failed"


class InsufficientCredits(ProviderError):
    code = "provider.insufficient_credits"


class BadRequest(ProviderError):
    code = "provider.bad_request"


class ContentBlocked(ProviderError):
    """Provider safety filter blocked the content. We never route around safety filters."""

    code, fallback_ok = "provider.content_blocked", False


# ---------------- orchestration-level ----------------

class OrchestrationError(Exception):
    code = "llm.error"


@dataclass
class SkipReason:
    model_key: str
    reason: str


class NoEligibleModel(OrchestrationError):
    code = "llm.no_eligible_model"

    def __init__(self, task: str, skipped: list[SkipReason]):
        self.task = task
        self.skipped = skipped
        super().__init__(f"No eligible model for task {task}: " +
                         "; ".join(f"{s.model_key}: {s.reason}" for s in skipped))


class BudgetExceeded(OrchestrationError):
    code = "llm.budget_exceeded"

    def __init__(self, scope: str, spent: float, limit: float):
        self.scope, self.spent, self.limit = scope, spent, limit
        super().__init__(f"{scope} daily LLM budget exceeded: spent ${spent:.4f} of ${limit:.2f}")


@dataclass
class AttemptRecord:
    model_key: str
    provider: str
    attempt_no: int
    is_fallback: bool
    status: str                    # succeeded | failed | skipped | invalid_output
    error_code: str | None = None
    latency_ms: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)


class AllCandidatesFailed(OrchestrationError):
    code = "llm.all_candidates_failed"

    def __init__(self, task: str, attempts: list[AttemptRecord], last_error: Exception | None):
        self.task, self.attempts, self.last_error = task, attempts, last_error
        super().__init__(f"All candidate models failed for task {task}")


class GenerationStopped(OrchestrationError):
    """A non-fallback-able error (e.g. content blocked) ended orchestration."""

    code = "llm.stopped"

    def __init__(self, cause: ProviderError, attempts: list[AttemptRecord]):
        self.cause, self.attempts = cause, attempts
        super().__init__(f"Generation stopped: {cause.code}")


class StreamInterrupted(OrchestrationError):
    """Stream failed after output began; we never splice two models' output together."""

    code = "llm.stream_interrupted"
