"""M1: configuration, IDs, error contract, request IDs, logging redaction, health."""

from __future__ import annotations

import json
import logging
import uuid

import pytest
from pydantic import ValidationError

from framevault.core.config import Settings
from framevault.core.ids import uuid7
from framevault.core.logging import REDACTED, JsonFormatter, RedactionFilter


def test_settings_reject_non_postgres_url():
    with pytest.raises(ValidationError):
        Settings(database_url="sqlite:///x.db")


def test_settings_require_database_url(monkeypatch):
    monkeypatch.delenv("FV_DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_secret_not_in_repr():
    s = Settings(database_url="postgresql+psycopg://u:supersecret@h/db", _env_file=None)
    assert "supersecret" not in repr(s)


def test_uuid7_version_and_ordering():
    ids = [uuid7() for _ in range(2000)]
    assert all(i.version == 7 and i.variant == uuid.RFC_4122 for i in ids)
    assert ids == sorted(ids), "uuid7 must be monotonic within a process"
    assert len(set(ids)) == len(ids)


def test_redaction_filter_removes_content_and_secrets():
    record = logging.LogRecord("t", logging.INFO, "f", 1, "story_saved", None, None)
    record.text = "INT. SECRET LAB - NIGHT"
    record.password = "hunter2"
    record.scene_count = 3
    RedactionFilter().filter(record)
    out = json.loads(JsonFormatter().format(record))
    assert out["text"] == REDACTED and out["password"] == REDACTED
    assert out["scene_count"] == 3
    assert "SECRET LAB" not in json.dumps(out)


def test_healthz_and_readyz(client):
    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/readyz").json() == {"status": "ready"}


def test_problem_json_and_request_id_generated(client):
    r = client.get("/api/v1/nope")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")
    body = r.json()
    assert body["code"] == "not_found"
    assert body["request_id"] == r.headers["X-Request-ID"]


def test_safe_incoming_request_id_is_echoed_and_unsafe_is_replaced(client):
    assert client.get("/healthz", headers={"X-Request-ID": "abc-12345"}).headers["X-Request-ID"] == "abc-12345"
    replaced = client.get("/healthz", headers={"X-Request-ID": "<script>"}).headers["X-Request-ID"]
    assert replaced != "<script>" and uuid.UUID(replaced).version == 7


def test_validation_errors_do_not_echo_input(make_actor):
    a = make_actor()
    secret_title = "x" * 201 + "MY-SECRET-STORY"
    r = a.client.post("/api/v1/projects", json={"title": secret_title}, headers=a.h())
    assert r.status_code == 422
    assert r.json()["code"] == "validation_error"
    assert "MY-SECRET-STORY" not in r.text
