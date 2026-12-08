"""M2: project lifecycle, optimistic concurrency, and the authorization matrix."""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from framevault.audit.models import AuditEvent
from framevault.identity.models import WorkspaceMember

P = "/api/v1/projects"


def _create(actor, **overrides):
    body = {"title": "Kaalam", "primary_language": "te", "dialogue_languages": ["te", "en"], **overrides}
    r = actor.client.post(P, json=body, headers=actor.h())
    assert r.status_code == 201, r.text
    return r.json()


def test_create_with_defaults(make_actor):
    a = make_actor()
    p = _create(a)
    assert p["preservation_mode"] == "strict"  # strict story preservation is the default
    assert p["format_profile"] == "hollywood" and p["paper_size"] == "letter"
    assert p["row_version"] == 1 and p["workspace_id"] == str(a.workspace.id)
    assert uuid.UUID(p["id"]).version == 7


def test_timestamps_are_utc(make_actor):
    p = _create(make_actor())
    assert p["created_at"].endswith(("+00:00", "Z")) and p["updated_at"].endswith(("+00:00", "Z"))


def test_title_trimmed_and_blank_rejected(make_actor):
    a = make_actor()
    assert _create(a, title="  Kaalam  ")["title"] == "Kaalam"
    assert a.client.post(P, json={"title": "   "}, headers=a.h()).status_code == 422


@pytest.mark.parametrize("field,value", [
    ("primary_language", "not a language"),
    ("format_profile", "bollywood_guess"),
    ("paper_size", "legal"),
    ("preservation_mode", "anything_goes"),
])
def test_invalid_settings_rejected(make_actor, field, value):
    a = make_actor()
    r = a.client.post(P, json={"title": "T", field: value}, headers=a.h())
    assert r.status_code == 422


def test_indian_base_profile_and_a4_accepted(make_actor):
    a = make_actor()
    p = _create(a, format_profile="indian_base", paper_size="a4")
    assert (p["format_profile"], p["paper_size"]) == ("indian_base", "a4")


def test_list_is_paginated_newest_first(make_actor):
    a = make_actor()
    ids = [_create(a, title=f"P{i}")["id"] for i in range(5)]
    r1 = a.client.get(P, params={"limit": 2}).json()
    assert [p["id"] for p in r1["items"]] == ids[::-1][:2] and r1["next_cursor"]
    r2 = a.client.get(P, params={"limit": 2, "cursor": r1["next_cursor"]}).json()
    r3 = a.client.get(P, params={"limit": 2, "cursor": r2["next_cursor"]}).json()
    assert [p["id"] for p in r2["items"] + r3["items"]] == ids[::-1][2:]
    assert r3["next_cursor"] is None
    assert a.client.get(P, params={"cursor": "garbage"}).status_code == 400


def test_update_increments_version_and_detects_conflicts(make_actor):
    a = make_actor()
    p = _create(a)
    r = a.client.patch(f"{P}/{p['id']}", json={"row_version": 1, "title": "Kaalam II"}, headers=a.h())
    assert r.status_code == 200 and r.json()["row_version"] == 2 and r.json()["title"] == "Kaalam II"
    stale = a.client.patch(f"{P}/{p['id']}", json={"row_version": 1, "title": "Overwrite"}, headers=a.h())
    assert stale.status_code == 409 and stale.json()["code"] == "project.version_conflict"
    assert a.client.get(f"{P}/{p['id']}").json()["title"] == "Kaalam II"  # no silent overwrite


def test_delete_requires_exact_title_and_hides_project(make_actor, db):
    a = make_actor()
    p = _create(a)
    bad = a.client.request("DELETE", f"{P}/{p['id']}", json={"confirm_title": "kaalam"}, headers=a.h())
    assert bad.status_code == 422 and bad.json()["code"] == "project.confirmation_mismatch"
    ok = a.client.request("DELETE", f"{P}/{p['id']}", json={"confirm_title": "Kaalam"}, headers=a.h())
    assert ok.status_code == 204
    assert a.client.get(f"{P}/{p['id']}").status_code == 404
    assert a.client.get(P).json()["items"] == []
    actions = db.scalars(select(AuditEvent.action).where(AuditEvent.target_type == "project")).all()
    assert actions == ["project.created", "project.deleted"]


# ---------------- Authorization matrix (T-2121, T-2041) ----------------

def _endpoints(pid: str):
    return [
        ("GET", P, None),
        ("POST", P, {"title": "X"}),
        ("GET", f"{P}/{pid}", None),
        ("PATCH", f"{P}/{pid}", {"row_version": 1, "title": "Y"}),
        ("DELETE", f"{P}/{pid}", {"confirm_title": "Kaalam"}),
    ]


def test_anonymous_gets_401_everywhere(make_actor, client: TestClient):
    owner = make_actor()
    pid = _create(owner)["id"]
    for method, url, body in _endpoints(pid):
        r = client.request(method, url, json=body)
        assert r.status_code == 401, (method, url)


def test_other_workspace_cannot_see_or_touch_project(make_actor):
    owner, intruder = make_actor("Owner"), make_actor("Intruder")
    pid = _create(owner)["id"]
    for method, url, body in _endpoints(pid):
        if url == P:
            continue  # collection endpoints are scoped, checked below
        r = intruder.client.request(method, url, json=body, headers=intruder.h())
        assert r.status_code == 404, (method, url, r.status_code)
        assert r.json()["code"] == "project.not_found"
    assert intruder.client.get(P).json()["items"] == []
    # Owner's project is untouched.
    assert owner.client.get(f"{P}/{pid}").json()["row_version"] == 1


def test_cannot_select_a_workspace_you_do_not_belong_to(make_actor):
    owner, intruder = make_actor("Owner"), make_actor("Intruder")
    _create(owner)
    r = intruder.client.get(P, headers={"X-Workspace-ID": str(owner.workspace.id)})
    assert r.status_code == 404 and r.json()["code"] == "workspace.not_found"


@pytest.mark.parametrize("role,can_write,can_delete", [
    ("owner", True, True),
    ("editor", True, False),
    ("reviewer", False, False),
    ("viewer", False, False),
])
def test_role_permissions_in_shared_workspace(make_actor, db, role, can_write, can_delete):
    owner, member = make_actor("Owner"), make_actor("Member")
    pid = _create(owner)["id"]
    db.add(WorkspaceMember(workspace_id=owner.workspace.id, user_id=member.user.id, role=role))
    db.commit()
    ws = {"X-Workspace-ID": str(owner.workspace.id)}

    assert member.client.get(f"{P}/{pid}", headers=ws).status_code == 200
    w = member.client.patch(f"{P}/{pid}", json={"row_version": 1, "title": "Kaalam"}, headers=member.h(**ws))
    assert w.status_code == (200 if can_write else 403)
    c = member.client.post(P, json={"title": "New"}, headers=member.h(**ws))
    assert c.status_code == (201 if can_write else 403)
    d = member.client.request("DELETE", f"{P}/{pid}", json={"confirm_title": "Kaalam"}, headers=member.h(**ws))
    assert d.status_code == (204 if can_delete else 403)
