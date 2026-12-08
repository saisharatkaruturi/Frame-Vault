"""Centralized LLM orchestration (D-016).

All AI calls in FrameVault go through :class:`framevault.ai.orchestrator.LLMOrchestrator`.
Business code names a *task* (``Task.STORY_BIBLE``), never a provider or model.
"""
