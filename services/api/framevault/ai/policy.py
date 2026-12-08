"""Data-use policy gate (D-016).

Confidential story content may be sent to a provider/model only if BOTH:
  1. the provider's data-use terms for the effective account tier are appropriate
     (no training on inputs AND no human review), and
  2. the tier is paid, or the project has explicit recorded consent for that provider.
Unknown terms are treated as inappropriate. Non-confidential content is unrestricted.
"""

from __future__ import annotations

from framevault.ai.config import ProviderConfig
from framevault.ai.types import ContentClass


def ineligibility_reason(*, provider: str, provider_cfg: ProviderConfig, effective_tier: str,
                         content_class: ContentClass, consented_providers: frozenset[str]) -> str | None:
    if content_class != ContentClass.CONFIDENTIAL_STORY:
        return None
    policy = provider_cfg.data_policy.get(effective_tier)  # type: ignore[call-overload]
    if policy is None:
        return f"policy.unknown_terms ({effective_tier} tier)"
    if not policy.appropriate_for_confidential:
        return (f"policy.terms_not_appropriate ({effective_tier} tier: trains_on_inputs="
                f"{policy.trains_on_inputs}, human_review={policy.human_review})")
    if effective_tier == "free" and provider not in consented_providers:
        return "policy.free_tier_requires_consent"
    return None
