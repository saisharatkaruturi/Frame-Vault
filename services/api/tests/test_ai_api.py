"""AI status and consent endpoints."""

from __future__ import annotations

from framevault.identity.models import WorkspaceMember


def _project(a):
    return a.client.post("/api/v1/projects", json={"title": "Kaalam"}, headers=a.h()).json()["id"]


def test_status_requires_auth(client):
    assert client.get("/api/v1/ai/status").status_code == 401


def test_status_reports_tiers_routes_and_budget(make_actor):
    a = make_actor()
    s = a.client.get("/api/v1/ai/status").json()
    gem = next(p for p in s["providers"] if p["name"] == "gemini")
    assert gem["effective_tier"] == "free"
    assert gem["confidential_story_allowed_without_consent"] is False
    assert gem["blocked_reason"].startswith("policy.terms_not_appropriate")
    orr = next(p for p in s["providers"] if p["name"] == "openrouter")
    assert orr["confidential_story_allowed_without_consent"] is True
    tasks = {r["task"]: r for r in s["routes"]}
    assert tasks["scene_generation"]["allow_downgrade"] is False
    assert s["daily_budget_usd_global"] > 0 and s["spend_today_usd_workspace"] == 0
    assert "api_key" not in str(s).lower()


def test_consent_lifecycle_and_honest_note(make_actor):
    a = make_actor()
    pid = _project(a)
    r = a.client.post(f"/api/v1/projects/{pid}/ai-consents", json={"provider": "gemini"}, headers=a.h())
    assert r.status_code == 201
    assert "still blocked" in r.json()["note"]  # consent cannot override free-tier Gemini terms
    assert [c["provider"] for c in a.client.get(f"/api/v1/projects/{pid}/ai-consents").json()] == ["gemini"]
    assert a.client.delete(f"/api/v1/projects/{pid}/ai-consents/gemini", headers=a.h()).status_code == 204
    assert a.client.get(f"/api/v1/projects/{pid}/ai-consents").json() == []


def test_consent_rejects_unknown_provider(make_actor):
    a = make_actor()
    pid = _project(a)
    r = a.client.post(f"/api/v1/projects/{pid}/ai-consents", json={"provider": "acme"}, headers=a.h())
    assert r.status_code == 422


def test_consent_is_owner_only_and_workspace_scoped(make_actor, db):
    owner, other = make_actor("Owner"), make_actor("Other")
    pid = _project(owner)
    r = other.client.post(f"/api/v1/projects/{pid}/ai-consents", json={"provider": "gemini"}, headers=other.h())
    assert r.status_code == 404
    db.add(WorkspaceMember(workspace_id=owner.workspace.id, user_id=other.user.id, role="editor"))
    db.commit()
    ws = {"X-Workspace-ID": str(owner.workspace.id)}
    r = other.client.post(f"/api/v1/projects/{pid}/ai-consents", json={"provider": "gemini"},
                          headers=other.h(**ws))
    assert r.status_code == 403
