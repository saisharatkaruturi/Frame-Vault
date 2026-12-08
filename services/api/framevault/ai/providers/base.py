from __future__ import annotations

import json
from abc import ABC, abstractmethod
from collections.abc import Iterator

import httpx

from framevault.ai.errors import ProviderTimeout, ProviderUnavailable
from framevault.ai.types import LLMRequest, ProviderResponse, StreamEvent


class LLMProvider(ABC):
    """Provider adapter: translates the neutral LLMRequest to one vendor's wire format."""

    name: str

    def __init__(self, *, api_key: str, base_url: str, timeout_seconds: float,
                 http: httpx.Client | None = None):
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = httpx.Timeout(timeout_seconds, connect=10.0)
        self._http = http or httpx.Client()

    @abstractmethod
    def generate(self, request: LLMRequest, *, model: str, max_output_tokens: int,
                 temperature: float | None) -> ProviderResponse: ...

    @abstractmethod
    def stream(self, request: LLMRequest, *, model: str, max_output_tokens: int,
               temperature: float | None) -> Iterator[StreamEvent]: ...

    # ---- shared helpers ----
    def _post(self, url: str, *, headers: dict[str, str], body: dict, params: dict | None = None) -> httpx.Response:
        try:
            return self._http.post(url, headers=headers, json=body, params=params, timeout=self._timeout)
        except httpx.TimeoutException as e:
            raise ProviderTimeout(f"{self.name} timed out") from e
        except httpx.TransportError as e:
            raise ProviderUnavailable(f"{self.name} transport error: {type(e).__name__}") from e

    def _stream_sse(self, url: str, *, headers: dict[str, str], body: dict,
                    params: dict | None = None) -> Iterator[tuple[httpx.Response, dict | None]]:
        """Yield (response, parsed_json_event). The first yield has event None so the
        caller can inspect the HTTP status before reading the body."""
        try:
            with self._http.stream("POST", url, headers=headers, json=body, params=params,
                                   timeout=self._timeout) as resp:
                yield resp, None
                for line in resp.iter_lines():
                    if not line or line.startswith(":") or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        return
                    try:
                        yield resp, json.loads(data)
                    except json.JSONDecodeError:
                        continue
        except httpx.TimeoutException as e:
            raise ProviderTimeout(f"{self.name} stream timed out") from e
        except httpx.TransportError as e:
            raise ProviderUnavailable(f"{self.name} stream transport error: {type(e).__name__}") from e


def parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        return None
