"""Google Gemini (Generative Language API, REST v1beta).

Wire format verified live on 2026-11-30 (generateContent with
``generationConfig.responseMimeType`` + ``responseJsonSchema``; usageMetadata incl.
``thoughtsTokenCount``; ``modelVersion`` may differ from the requested model;
429 bodies carry ``QuotaFailure`` with ``*-FreeTier`` quota ids and ``RetryInfo``).
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import httpx

from framevault.ai.errors import (
    AuthFailed,
    BadRequest,
    ContentBlocked,
    MalformedResponse,
    ModelUnavailable,
    ProviderError,
    ProviderUnavailable,
    QuotaExhausted,
    RateLimited,
)
from framevault.ai.providers.base import LLMProvider
from framevault.ai.types import LLMRequest, ProviderResponse, Role, StreamEvent, Usage

_BLOCK_FINISH = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "RECITATION", "IMAGE_SAFETY"}
# A provider-requested wait longer than this means "quota exhausted for now", not "rate limited".
MAX_RETRY_AFTER_SECONDS = 60.0


def _duration_seconds(v: str | None) -> float | None:
    if not v or not v.endswith("s"):
        return None
    try:
        return float(v[:-1])
    except ValueError:
        return None


class GeminiProvider(LLMProvider):
    name = "gemini"

    def _headers(self) -> dict[str, str]:
        return {"x-goog-api-key": self._api_key, "Content-Type": "application/json"}

    def _body(self, request: LLMRequest, max_output_tokens: int, temperature: float | None) -> dict[str, Any]:
        gen: dict[str, Any] = {"maxOutputTokens": max_output_tokens}
        if temperature is not None:
            gen["temperature"] = temperature
        if request.json_schema is not None:
            gen["responseMimeType"] = "application/json"
            gen["responseJsonSchema"] = request.json_schema
        body: dict[str, Any] = {
            "contents": [
                {"role": "model" if m.role == Role.ASSISTANT else "user", "parts": [{"text": m.text}]}
                for m in request.messages
            ],
            "generationConfig": gen,
        }
        if request.system:
            body["systemInstruction"] = {"parts": [{"text": request.system}]}
        return body

    # ---- error mapping ----
    def _raise_for_status(self, resp: httpx.Response) -> None:
        if resp.status_code < 400:
            return
        try:
            err = resp.json().get("error", {})
        except ValueError:
            err = {}
        msg = str(err.get("message", ""))[:300]
        status = resp.status_code
        details = err.get("details") or []
        if status == 429:
            quota_ids = [v.get("quotaId", "") for d in details if "QuotaFailure" in d.get("@type", "")
                         for v in d.get("violations", [])]
            delay = next((_duration_seconds(d.get("retryDelay")) for d in details
                          if "RetryInfo" in d.get("@type", "")), None)
            free = any("FreeTier" in q for q in quota_ids)
            daily = any("PerDay" in q for q in quota_ids)
            if daily or (delay is not None and delay > MAX_RETRY_AFTER_SECONDS):
                raise QuotaExhausted(msg, free_tier=free, http_status=status, retry_after=delay)
            raise RateLimited(msg, http_status=status, retry_after=delay)
        reasons = {d.get("reason") for d in details if "ErrorInfo" in d.get("@type", "")}
        if status in (401, 403) or "API_KEY_INVALID" in reasons:
            raise AuthFailed(msg, http_status=status)
        if status == 404:
            raise ModelUnavailable(msg, http_status=status)
        if status == 400:
            raise BadRequest(msg, http_status=status)
        if status >= 500:
            raise ProviderUnavailable(msg, http_status=status)
        raise ProviderError(msg, http_status=status)

    @staticmethod
    def _usage(meta: dict[str, Any] | None) -> Usage:
        meta = meta or {}
        return Usage(
            input_tokens=int(meta.get("promptTokenCount", 0)),
            output_tokens=int(meta.get("candidatesTokenCount", 0)),
            reasoning_tokens=int(meta.get("thoughtsTokenCount", 0)),
            total_tokens=int(meta.get("totalTokenCount", 0)),
        )

    @staticmethod
    def _check_blocked(payload: dict[str, Any]) -> None:
        fb = payload.get("promptFeedback") or {}
        if fb.get("blockReason"):
            raise ContentBlocked(f"prompt blocked: {fb['blockReason']}")
        for c in payload.get("candidates") or []:
            if c.get("finishReason") in _BLOCK_FINISH:
                raise ContentBlocked(f"output blocked: {c['finishReason']}")

    @staticmethod
    def _text(candidate: dict[str, Any]) -> str:
        parts = (candidate.get("content") or {}).get("parts") or []
        return "".join(p.get("text", "") for p in parts if not p.get("thought"))

    @staticmethod
    def _finish(reason: str | None) -> str:
        return {"STOP": "stop", "MAX_TOKENS": "max_tokens"}.get(reason or "", "other")

    def generate(self, request: LLMRequest, *, model: str, max_output_tokens: int,
                 temperature: float | None) -> ProviderResponse:
        resp = self._post(f"{self._base_url}/models/{model}:generateContent", headers=self._headers(),
                          body=self._body(request, max_output_tokens, temperature))
        self._raise_for_status(resp)
        try:
            payload = resp.json()
        except ValueError as e:
            raise MalformedResponse("gemini returned non-JSON") from e
        self._check_blocked(payload)
        cands = payload.get("candidates") or []
        if not cands:
            raise MalformedResponse("gemini returned no candidates")
        return ProviderResponse(
            text=self._text(cands[0]), finish_reason=self._finish(cands[0].get("finishReason")),
            usage=self._usage(payload.get("usageMetadata")), served_model=payload.get("modelVersion"),
            provider_request_id=payload.get("responseId"),
        )

    def stream(self, request: LLMRequest, *, model: str, max_output_tokens: int,
               temperature: float | None) -> Iterator[StreamEvent]:
        chunks: list[str] = []
        usage, served, rid, finish = Usage(), None, None, None
        for resp, event in self._stream_sse(f"{self._base_url}/models/{model}:streamGenerateContent",
                                            headers=self._headers(), params={"alt": "sse"},
                                            body=self._body(request, max_output_tokens, temperature)):
            if event is None:
                if resp.status_code >= 400:
                    resp.read()
                    self._raise_for_status(resp)
                continue
            if "error" in event:
                raise ProviderUnavailable(str(event["error"].get("message", ""))[:300])
            self._check_blocked(event)
            for c in event.get("candidates") or []:
                delta = self._text(c)
                if delta:
                    chunks.append(delta)
                    yield StreamEvent(delta=delta)
                finish = c.get("finishReason") or finish
            if event.get("usageMetadata"):
                usage = self._usage(event["usageMetadata"])
            served = event.get("modelVersion") or served
            rid = event.get("responseId") or rid
        yield StreamEvent(final=ProviderResponse(text="".join(chunks), finish_reason=self._finish(finish),
                                                 usage=usage, served_model=served, provider_request_id=rid))
