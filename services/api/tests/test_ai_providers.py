"""Provider adapter contract tests (wire format in, normalized result/error out).

These use httpx.MockTransport. They verify our translation layer against payload
shapes captured from the live Gemini API on 2026-11-30 and OpenRouter's documented
format. They are NOT evidence of live integration (see test_ai_live.py).
"""

from __future__ import annotations

import json

import httpx
import pytest

from framevault.ai.errors import (
    AuthFailed,
    BadRequest,
    ContentBlocked,
    InsufficientCredits,
    ModelUnavailable,
    ProviderTimeout,
    ProviderUnavailable,
    QuotaExhausted,
    RateLimited,
)
from framevault.ai.providers.gemini import GeminiProvider
from framevault.ai.providers.openrouter import OpenRouterProvider
from framevault.ai.types import ContentClass, LLMRequest, Message, Role

SCHEMA = {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}
REQ = LLMRequest(system="Extract.", content_class=ContentClass.NON_CONFIDENTIAL, json_schema=SCHEMA,
                 messages=(Message(Role.USER, "Ravi meets Lakshmi."), Message(Role.ASSISTANT, "{}"),
                           Message(Role.USER, "again")))


def _client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def gemini(handler) -> GeminiProvider:
    return GeminiProvider(api_key="test-key", base_url="https://g.test/v1beta", timeout_seconds=5,
                          http=_client(handler))


def openrouter(handler, **kw) -> OpenRouterProvider:
    return OpenRouterProvider(api_key="or-key", base_url="https://or.test/api/v1", timeout_seconds=5,
                              http=_client(handler), **kw)


def _gen(p, model="m"):
    return p.generate(REQ, model=model, max_output_tokens=100, temperature=0.2)


# ------------------------------------------------------------------ Gemini

GEMINI_OK = {
    "candidates": [{"content": {"role": "model", "parts": [
        {"text": "thinking...", "thought": True}, {"text": '{"name":"Ravi"}'}]}, "finishReason": "STOP"}],
    "usageMetadata": {"promptTokenCount": 29, "candidatesTokenCount": 22, "totalTokenCount": 494,
                      "thoughtsTokenCount": 443},
    "modelVersion": "gemini-3.6-flash", "responseId": "resp-1",
}

# Shape captured from the live API (message shortened).
GEMINI_FREE_TIER_DAILY_429 = {"error": {"code": 429, "status": "RESOURCE_EXHAUSTED",
    "message": "You exceeded your current quota, please check your plan and billing details.",
    "details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [
            {"quotaId": "GenerateContentInputTokensPerModelPerDay-FreeTier"},
            {"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier"}]},
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "80524s"}]}}


def test_gemini_request_shape_and_response_parsing():
    seen = {}

    def handler(req: httpx.Request):
        seen["url"], seen["headers"], seen["body"] = str(req.url), req.headers, json.loads(req.content)
        return httpx.Response(200, json=GEMINI_OK)

    r = _gen(gemini(handler), model="gemini-3.5-flash")
    assert seen["url"] == "https://g.test/v1beta/models/gemini-3.5-flash:generateContent"
    assert seen["headers"]["x-goog-api-key"] == "test-key" and "test-key" not in seen["url"]
    b = seen["body"]
    assert b["systemInstruction"] == {"parts": [{"text": "Extract."}]}
    assert [c["role"] for c in b["contents"]] == ["user", "model", "user"]
    assert b["generationConfig"] == {"maxOutputTokens": 100, "temperature": 0.2,
                                     "responseMimeType": "application/json", "responseJsonSchema": SCHEMA}
    assert r.text == '{"name":"Ravi"}'  # thought parts excluded
    assert (r.usage.input_tokens, r.usage.output_tokens, r.usage.reasoning_tokens) == (29, 22, 443)
    assert r.usage.billable_output_tokens == 465
    assert r.served_model == "gemini-3.6-flash" and r.provider_request_id == "resp-1"
    assert r.finish_reason == "stop"


@pytest.mark.parametrize("status,body,exc", [
    (429, GEMINI_FREE_TIER_DAILY_429, QuotaExhausted),
    (429, {"error": {"code": 429, "message": "slow down", "details": [
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "7s"}]}}, RateLimited),
    (503, {"error": {"code": 503, "message": "high demand", "status": "UNAVAILABLE"}}, ProviderUnavailable),
    (404, {"error": {"code": 404, "message": "no longer available to new users"}}, ModelUnavailable),
    (400, {"error": {"code": 400, "message": "API key not valid", "details": [
        {"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "API_KEY_INVALID"}]}}, AuthFailed),
    (400, {"error": {"code": 400, "message": "bad schema"}}, BadRequest),
])
def test_gemini_error_mapping(status, body, exc):
    with pytest.raises(exc) as ei:
        _gen(gemini(lambda req: httpx.Response(status, json=body)))
    if exc is QuotaExhausted:
        assert ei.value.free_tier is True and ei.value.retry_after == 80524.0
    if exc is RateLimited:
        assert ei.value.retry_after == 7.0


def test_gemini_blocked_prompt_and_output():
    blocked_prompt = {"promptFeedback": {"blockReason": "SAFETY"}}
    with pytest.raises(ContentBlocked):
        _gen(gemini(lambda req: httpx.Response(200, json=blocked_prompt)))
    blocked_out = {"candidates": [{"content": {"parts": []}, "finishReason": "SAFETY"}]}
    with pytest.raises(ContentBlocked):
        _gen(gemini(lambda req: httpx.Response(200, json=blocked_out)))


def test_gemini_max_tokens_and_timeout():
    trunc = {**GEMINI_OK, "candidates": [{**GEMINI_OK["candidates"][0], "finishReason": "MAX_TOKENS"}]}
    assert _gen(gemini(lambda req: httpx.Response(200, json=trunc))).finish_reason == "max_tokens"

    def slow(req):
        raise httpx.ReadTimeout("slow", request=req)
    with pytest.raises(ProviderTimeout):
        _gen(gemini(slow))


def test_gemini_streaming():
    events = [
        {"candidates": [{"content": {"parts": [{"text": "INT. "}]}}], "modelVersion": "gemini-x", "responseId": "r"},
        {"candidates": [{"content": {"parts": [{"text": "HOUSE"}]}, "finishReason": "STOP"}],
         "usageMetadata": {"promptTokenCount": 5, "candidatesTokenCount": 2, "totalTokenCount": 7}},
    ]
    sse = "".join(f"data: {json.dumps(e)}\r\n\r\n" for e in events)

    def handler(req):
        assert req.url.path.endswith(":streamGenerateContent") and req.url.params["alt"] == "sse"
        return httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})

    out = list(gemini(handler).stream(REQ, model="m", max_output_tokens=10, temperature=None))
    assert [e.delta for e in out if e.delta] == ["INT. ", "HOUSE"]
    final = out[-1].final
    assert final.text == "INT. HOUSE" and final.usage.output_tokens == 2 and final.served_model == "gemini-x"


def test_gemini_streaming_http_error_before_output():
    with pytest.raises(QuotaExhausted):
        list(gemini(lambda req: httpx.Response(429, json=GEMINI_FREE_TIER_DAILY_429)).stream(
            REQ, model="m", max_output_tokens=10, temperature=None))


# ------------------------------------------------------------------ OpenRouter

OR_OK = {"id": "gen-1", "model": "anthropic/claude-opus-5.5",
         "choices": [{"message": {"role": "assistant", "content": '{"name":"Ravi"}'}, "finish_reason": "stop"}],
         "usage": {"prompt_tokens": 40, "completion_tokens": 30, "total_tokens": 70,
                   "completion_tokens_details": {"reasoning_tokens": 10}, "cost": 0.00123}}


def test_openrouter_request_enforces_privacy_and_schema():
    seen = {}

    def handler(req):
        seen["url"], seen["headers"], seen["body"] = str(req.url), req.headers, json.loads(req.content)
        return httpx.Response(200, json=OR_OK)

    r = _gen(openrouter(handler), model="anthropic/claude-opus-5.5")
    assert seen["url"] == "https://or.test/api/v1/chat/completions"
    assert seen["headers"]["authorization"] == "Bearer or-key"
    b = seen["body"]
    assert b["provider"]["data_collection"] == "deny" and b["provider"]["zdr"] is True
    assert b["provider"]["require_parameters"] is True
    assert b["response_format"]["type"] == "json_schema" and b["response_format"]["json_schema"]["schema"] == SCHEMA
    assert [m["role"] for m in b["messages"]] == ["system", "user", "assistant", "user"]
    assert b["max_tokens"] == 100 and b["temperature"] == 0.2 and "stream" not in b
    assert r.text == '{"name":"Ravi"}' and r.served_model == "anthropic/claude-opus-5.5"
    assert (r.usage.input_tokens, r.usage.output_tokens, r.usage.reasoning_tokens) == (40, 20, 10)
    assert r.usage.provider_cost_usd == pytest.approx(0.00123)


@pytest.mark.parametrize("status,exc", [(400, BadRequest), (401, AuthFailed), (402, InsufficientCredits),
                                        (403, ContentBlocked), (404, ModelUnavailable), (408, ProviderTimeout),
                                        (429, RateLimited), (502, ProviderUnavailable), (503, ProviderUnavailable)])
def test_openrouter_error_mapping(status, exc):
    def handler(req):
        return httpx.Response(status, json={"error": {"code": status, "message": "x"}}, headers={"retry-after": "3"})
    with pytest.raises(exc) as ei:
        _gen(openrouter(handler))
    if exc is RateLimited:
        assert ei.value.retry_after == 3.0


def test_openrouter_upstream_error_inside_200():
    body = {"error": {"code": 503, "message": "upstream overloaded"}}
    with pytest.raises(ProviderUnavailable):
        _gen(openrouter(lambda req: httpx.Response(200, json=body)))


def test_openrouter_content_filter_finish():
    body = {**OR_OK, "choices": [{"message": {"content": ""}, "finish_reason": "content_filter"}]}
    with pytest.raises(ContentBlocked):
        _gen(openrouter(lambda req: httpx.Response(200, json=body)))


def test_openrouter_zdr_can_be_disabled_in_config():
    seen = {}

    def handler(req):
        seen["body"] = json.loads(req.content)
        return httpx.Response(200, json=OR_OK)
    _gen(openrouter(handler, zdr=False))
    assert "zdr" not in seen["body"]["provider"] and seen["body"]["provider"]["data_collection"] == "deny"


def test_openrouter_streaming():
    chunks = [
        ": OPENROUTER PROCESSING",
        'data: {"id":"g","model":"m-served","choices":[{"delta":{"content":"EXT. "}}]}',
        'data: {"id":"g","choices":[{"delta":{"content":"FIELD"},"finish_reason":"stop"}]}',
        'data: {"id":"g","choices":[],"usage":{"prompt_tokens":3,"completion_tokens":2,"total_tokens":5,"cost":0.0001}}',
        "data: [DONE]",
    ]

    def handler(req):
        assert json.loads(req.content)["stream"] is True
        return httpx.Response(200, text="\n\n".join(chunks) + "\n\n", headers={"content-type": "text/event-stream"})

    out = list(openrouter(handler).stream(REQ, model="m", max_output_tokens=10, temperature=None))
    assert [e.delta for e in out if e.delta] == ["EXT. ", "FIELD"]
    final = out[-1].final
    assert final.text == "EXT. FIELD" and final.served_model == "m-served"
    assert final.usage.provider_cost_usd == pytest.approx(0.0001)
