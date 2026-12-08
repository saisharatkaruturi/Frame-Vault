"""OpenRouter (OpenAI-compatible chat completions).

Privacy: every request carries ``provider.data_collection = "deny"`` and, when
configured, ``provider.zdr = true`` so OpenRouter only routes to upstream endpoints
that do not train on / retain prompts. See docs/AI_ML_RAG_SPECIFICATION.md.
Not yet verified live (no API key configured as of 2026-11-30).
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import httpx

from framevault.ai.errors import (
    AuthFailed,
    BadRequest,
    ContentBlocked,
    InsufficientCredits,
    MalformedResponse,
    ModelUnavailable,
    ProviderError,
    ProviderTimeout,
    ProviderUnavailable,
    RateLimited,
)
from framevault.ai.providers.base import LLMProvider, parse_retry_after
from framevault.ai.types import LLMRequest, ProviderResponse, StreamEvent, Usage


class OpenRouterProvider(LLMProvider):
    name = "openrouter"

    def __init__(self, *, data_collection: str = "deny", zdr: bool = True, app_title: str = "FrameVault", **kw):
        super().__init__(**kw)
        self._data_collection = data_collection
        self._zdr = zdr
        self._app_title = app_title

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json",
                "X-Title": self._app_title}

    def _body(self, request: LLMRequest, model: str, max_output_tokens: int, temperature: float | None,
              stream: bool) -> dict[str, Any]:
        messages: list[dict[str, str]] = []
        if request.system:
            messages.append({"role": "system", "content": request.system})
        messages += [{"role": m.role.value, "content": m.text} for m in request.messages]
        provider_prefs: dict[str, Any] = {"data_collection": self._data_collection, "allow_fallbacks": True}
        if self._zdr:
            provider_prefs["zdr"] = True
        body: dict[str, Any] = {"model": model, "messages": messages, "max_tokens": max_output_tokens,
                                "provider": provider_prefs, "usage": {"include": True}}
        if temperature is not None:
            body["temperature"] = temperature
        if request.json_schema is not None:
            body["response_format"] = {"type": "json_schema",
                                       "json_schema": {"name": "output", "strict": True, "schema": request.json_schema}}
            provider_prefs["require_parameters"] = True  # only endpoints that honor response_format
        if stream:
            body["stream"] = True
        return body

    @staticmethod
    def _raise(status: int, err: dict[str, Any], retry_after: float | None = None) -> None:
        msg = str(err.get("message", ""))[:300]
        if status == 400:
            raise BadRequest(msg, http_status=status)
        if status == 401:
            raise AuthFailed(msg, http_status=status)
        if status == 402:
            raise InsufficientCredits(msg, http_status=status)
        if status == 403:
            raise ContentBlocked(msg, http_status=status)   # moderation flagged the input
        if status == 404:
            raise ModelUnavailable(msg, http_status=status)  # incl. "no endpoints match your data policy"
        if status == 408:
            raise ProviderTimeout(msg, http_status=status)
        if status == 429:
            raise RateLimited(msg, http_status=status, retry_after=retry_after)
        if status >= 500:
            raise ProviderUnavailable(msg, http_status=status)
        raise ProviderError(msg, http_status=status)

    def _check(self, resp: httpx.Response) -> dict[str, Any]:
        try:
            payload = resp.json()
        except ValueError as e:
            if resp.status_code >= 400:
                self._raise(resp.status_code, {"message": resp.text[:300]})
            raise MalformedResponse("openrouter returned non-JSON") from e
        if resp.status_code >= 400:
            self._raise(resp.status_code, payload.get("error") or {}, parse_retry_after(resp.headers.get("retry-after")))
        if isinstance(payload.get("error"), dict):  # upstream error delivered with HTTP 200
            err = payload["error"]
            self._raise(int(err.get("code") or 502), err)
        return payload

    @staticmethod
    def _usage(u: dict[str, Any] | None) -> Usage:
        u = u or {}
        details = u.get("completion_tokens_details") or {}
        reasoning = int(details.get("reasoning_tokens") or 0)
        completion = int(u.get("completion_tokens", 0))
        cost = u.get("cost")
        return Usage(input_tokens=int(u.get("prompt_tokens", 0)),
                     output_tokens=max(0, completion - reasoning), reasoning_tokens=reasoning,
                     total_tokens=int(u.get("total_tokens", 0)),
                     provider_cost_usd=float(cost) if cost is not None else None)

    @staticmethod
    def _finish(reason: str | None) -> str:
        if reason == "content_filter":
            raise ContentBlocked("output blocked: content_filter")
        return {"stop": "stop", "length": "max_tokens"}.get(reason or "", "other")

    def generate(self, request: LLMRequest, *, model: str, max_output_tokens: int,
                 temperature: float | None) -> ProviderResponse:
        resp = self._post(f"{self._base_url}/chat/completions", headers=self._headers(),
                          body=self._body(request, model, max_output_tokens, temperature, stream=False))
        payload = self._check(resp)
        choices = payload.get("choices") or []
        if not choices:
            raise MalformedResponse("openrouter returned no choices")
        ch = choices[0]
        if isinstance(ch.get("error"), dict):
            self._raise(int(ch["error"].get("code") or 502), ch["error"])
        return ProviderResponse(text=(ch.get("message") or {}).get("content") or "",
                                finish_reason=self._finish(ch.get("finish_reason")),
                                usage=self._usage(payload.get("usage")), served_model=payload.get("model"),
                                provider_request_id=payload.get("id"))

    def stream(self, request: LLMRequest, *, model: str, max_output_tokens: int,
               temperature: float | None) -> Iterator[StreamEvent]:
        chunks: list[str] = []
        usage, served, rid, finish = Usage(), None, None, None
        for resp, event in self._stream_sse(f"{self._base_url}/chat/completions", headers=self._headers(),
                                            body=self._body(request, model, max_output_tokens, temperature, True)):
            if event is None:
                if resp.status_code >= 400:
                    resp.read()
                    self._check(resp)
                continue
            if isinstance(event.get("error"), dict):
                self._raise(int(event["error"].get("code") or 502), event["error"])
            for ch in event.get("choices") or []:
                delta = (ch.get("delta") or {}).get("content") or ""
                if delta:
                    chunks.append(delta)
                    yield StreamEvent(delta=delta)
                finish = ch.get("finish_reason") or finish
            if event.get("usage"):
                usage = self._usage(event["usage"])
            served = event.get("model") or served
            rid = event.get("id") or rid
        yield StreamEvent(final=ProviderResponse(text="".join(chunks), finish_reason=self._finish(finish),
                                                 usage=usage, served_model=served, provider_request_id=rid))
