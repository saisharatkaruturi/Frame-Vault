"""M2: authentication, sessions, CSRF, throttling, audit."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from framevault.audit.models import AuditEvent
from framevault.identity.models import AuthSession, User
from framevault.identity.service import create_user_with_workspace
from tests.conftest import PASSWORD


def _login(client: TestClient, email: str, password: str = PASSWORD):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_login_sets_httponly_session_and_csrf_cookie(client, db):
    create_user_with_workspace(db, email="A@Example.com", password=PASSWORD, display_name="A")
    r = _login(client, "a@example.com")
    assert r.status_code == 200
    body = r.json()
    assert body["email"] == "a@example.com" and body["workspaces"][0]["role"] == "owner"
    cookies = r.headers.get_list("set-cookie")
    session_cookie = next(c for c in cookies if c.startswith("fv_session="))
    csrf_cookie = next(c for c in cookies if c.startswith("fv_csrf="))
    assert "HttpOnly" in session_cookie and "samesite=lax" in session_cookie.lower()
    assert "HttpOnly" not in csrf_cookie


def test_session_token_stored_only_as_hash(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    _login(client, "a@example.com")
    token = client.cookies.get("fv_session")
    stored = db.scalars(select(AuthSession.token_hash)).all()
    assert len(stored) == 1 and token not in stored and len(stored[0]) == 64


def test_password_hash_is_argon2id(db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    assert db.scalar(select(User.password_hash)).startswith("$argon2id$")


def test_short_password_rejected(db):
    with pytest.raises(ValueError):
        create_user_with_workspace(db, email="a@example.com", password="short", display_name="A")


def test_wrong_password_and_unknown_email_look_identical(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    r1 = _login(client, "a@example.com", "wrong password!!")
    r2 = _login(client, "nobody@example.com", "wrong password!!")
    assert r1.status_code == r2.status_code == 401
    strip = lambda j: {k: v for k, v in j.items() if k != "request_id"}  # noqa: E731
    assert strip(r1.json()) == strip(r2.json())
    assert r1.json()["code"] == "auth.invalid_credentials"


def test_disabled_user_cannot_login_or_use_session(client, db):
    user, _ = create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    assert _login(client, "a@example.com").status_code == 200
    user.disabled_at = datetime.now(UTC)
    db.commit()
    assert client.get("/api/v1/auth/me").status_code == 401
    assert _login(client, "a@example.com").status_code == 401


def test_expired_session_rejected(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    _login(client, "a@example.com")
    db.execute(text("UPDATE sessions SET expires_at = now() - interval '1 minute'"))
    db.commit()
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401 and r.json()["code"] == "auth.unauthenticated"


def test_logout_revokes_session_server_side(make_actor):
    a = make_actor()
    token = a.client.cookies.get("fv_session")
    assert a.client.post("/api/v1/auth/logout", headers=a.h()).status_code == 204
    # Replaying the old token must fail even if a client kept it.
    replay = TestClient(a.client.app, cookies={"fv_session": token})
    assert replay.get("/api/v1/auth/me").status_code == 401


def test_unsafe_requests_require_csrf_token(make_actor):
    a = make_actor()
    r = a.client.post("/api/v1/projects", json={"title": "T"})
    assert r.status_code == 403 and r.json()["code"] == "auth.csrf_failed"
    r = a.client.post("/api/v1/projects", json={"title": "T"}, headers={"X-CSRF-Token": "forged"})
    assert r.status_code == 403
    assert a.client.post("/api/v1/projects", json={"title": "T"}, headers=a.h()).status_code == 201


def test_foreign_origin_rejected(make_actor):
    a = make_actor()
    r = a.client.post("/api/v1/projects", json={"title": "T"}, headers=a.h(Origin="https://evil.example"))
    assert r.status_code == 403 and r.json()["code"] == "auth.bad_origin"


def test_login_throttled_after_repeated_failures(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    for _ in range(5):
        assert _login(client, "a@example.com", "bad password!!").status_code == 401
    r = _login(client, "a@example.com")  # even the right password is blocked while throttled
    assert r.status_code == 429 and int(r.headers["Retry-After"]) > 0


def test_audit_events_recorded_without_sensitive_data(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    _login(client, "a@example.com", "bad password!!")
    _login(client, "a@example.com")
    actions = db.scalars(select(AuditEvent.action).order_by(AuditEvent.id)).all()
    assert actions == ["user.created", "auth.login_failed", "auth.login"]
    dump = str(db.execute(text("SELECT details::text FROM audit_events")).all())
    assert "a@example.com" not in dump and PASSWORD not in dump


def test_audit_events_are_append_only(db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    for stmt in ("UPDATE audit_events SET action='tampered'", "DELETE FROM audit_events"):
        with pytest.raises(DBAPIError, match="append-only"):
            db.execute(text(stmt))
        db.rollback()


def test_me_requires_auth(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401 and r.json()["code"] == "auth.unauthenticated"


def test_session_expiry_is_set_from_ttl(client, db):
    create_user_with_workspace(db, email="a@example.com", password=PASSWORD, display_name="A")
    _login(client, "a@example.com")
    exp = db.scalar(select(AuthSession.expires_at))
    assert timedelta(days=13) < exp - datetime.now(UTC) <= timedelta(days=14)


# -- self-service registration (D-020) ---------------------------------------

def _register(client, **overrides):
    body = {"email": "new.writer@example.com", "password": "a long enough password", "display_name": "New Writer",
            **overrides}
    return client.post("/api/v1/auth/register", json=body)


def test_register_creates_user_workspace_and_signs_in(client):
    r = _register(client)
    assert r.status_code == 201, r.text
    me = r.json()
    assert me["email"] == "new.writer@example.com" and me["workspaces"][0]["role"] == "owner"
    assert client.get("/api/v1/auth/me").json()["id"] == me["id"]  # session cookie works
    csrf = client.cookies.get("fv_csrf")
    created = client.post("/api/v1/projects", json={"title": "First"}, headers={"X-CSRF-Token": csrf})
    assert created.status_code == 201


def test_register_duplicate_email_short_password_and_disabled(client, monkeypatch):
    from framevault.core.config import get_settings
    assert _register(client).status_code == 201
    dup = _register(client, email="NEW.WRITER@example.com")
    assert dup.status_code == 409 and dup.json()["code"] == "auth.email_taken"
    assert _register(client, email="x@example.com", password="short").status_code == 422
    assert _register(client, email="y@example.com", display_name="   ").status_code == 422
    monkeypatch.setattr(get_settings(), "registration_enabled", False)
    off = _register(client, email="z@example.com")
    assert off.status_code == 403 and off.json()["code"] == "auth.registration_disabled"


def test_register_rejects_foreign_origin_and_is_rate_limited(client):
    bad = client.post("/api/v1/auth/register", headers={"Origin": "https://evil.example"},
                      json={"email": "o@example.com", "password": "a long enough password", "display_name": "O"})
    assert bad.status_code == 403
    codes = [_register(client, email=f"u{i}@example.com").status_code for i in range(7)]
    assert 429 in codes
