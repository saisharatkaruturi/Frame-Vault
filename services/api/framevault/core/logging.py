"""Structured JSON logging with content redaction (T-2071, NFR-PRIV-1).

Story content must never reach logs. Any ``extra`` field whose name suggests
content or secrets is replaced with ``[REDACTED]``. Code must still avoid
passing content into log calls; this filter is a safety net.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime

from framevault.core.request_context import current_request_id

REDACTED = "[REDACTED]"
SENSITIVE_KEYS = frozenset({
    "text", "content", "body", "prompt", "completion", "story", "dialogue",
    "password", "password_hash", "token", "session_token", "api_key", "authorization",
    "cookie", "set-cookie", "email",
})

_STD_ATTRS = frozenset(vars(logging.LogRecord("", 0, "", 0, "", None, None)).keys()) | {"message", "asctime"}


class RedactionFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        for key in list(vars(record).keys()):
            if key in _STD_ATTRS:
                continue
            if key.lower() in SENSITIVE_KEYS:
                setattr(record, key, REDACTED)
        return True


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
            "request_id": current_request_id(),
        }
        for key, value in vars(record).items():
            if key not in _STD_ATTRS and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exc_type"] = record.exc_info[0].__name__ if record.exc_info[0] else None
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RedactionFilter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
