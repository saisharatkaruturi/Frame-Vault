"""M3 end-to-end: upload → immutable storage → job queue → worker → extraction (FR-ING-1..9)."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select, text, update
from sqlalchemy.exc import DBAPIError

from framevault.audit.models import AuditEvent
from framevault.identity.models import WorkspaceMember
from framevault.ingestion.models import ExtractedBlock, ExtractionRun, StoredFile
from framevault.jobs import worker
from framevault.jobs.models import Job
from framevault.jobs.queue import Outcome
from framevault.storage import get_store
from tests import docx_fixtures as fx

API = "/api/v1"
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _project(actor) -> str:
    r = actor.client.post(f"{API}/projects", json={"title": "Kaalam", "primary_language": "te"}, headers=actor.h())
    assert r.status_code == 201, r.text
    return r.json()["id"]


def _upload(actor, pid: str, data: bytes, name: str = "story.docx", **headers):
    return actor.client.post(f"{API}/projects/{pid}/files", files={"file": (name, data, DOCX_MIME)},
                             headers=actor.h(**headers))


def _drain() -> list[Job]:
    done = []
    while (job := worker.run_once("test-worker")) is not None:
        done.append(job)
    return done


def test_upload_extract_and_read_blocks(make_actor, db):
    a = make_actor()
    pid = _project(a)
    data = fx.python_docx_story()
    r = _upload(a, pid, data, name="..\\..\\evil/The Last Train.docx")
    assert r.status_code == 202, r.text
    body = r.json()
    f, job = body["file"], body["job"]
    assert body["duplicate"] is False and job["status"] == "queued" and job["type"] == "extract_text"
    assert f["sha256"] == hashlib.sha256(data).hexdigest() and f["size_bytes"] == len(data)
    assert f["original_filename"] == "The Last Train.docx"  # path components stripped

    row = db.get(StoredFile, f["id"])
    assert row.storage_key == f"objects/{a.workspace.id}/{f['id']}"  # keyed by ID, not filename
    assert get_store().path(row.storage_key).read_bytes() == data

    assert len(_drain()) == 1
    j = a.client.get(f"{API}/jobs/{job['id']}").json()
    assert j["status"] == "succeeded" and j["attempts"] == 1 and j["result"]["blocks"] == 12

    runs = a.client.get(f"{API}/files/{f['id']}/extractions").json()["items"]
    assert len(runs) == 1 and runs[0]["status"] == "succeeded" and runs[0]["provenance"] == "paragraph"
    assert runs[0]["extractor_name"] == "framevault-docx" and runs[0]["stats"]["tables"] == 1

    page1 = a.client.get(f"{API}/extractions/{runs[0]['id']}/blocks", params={"limit": 5}).json()
    page2 = a.client.get(f"{API}/extractions/{runs[0]['id']}/blocks",
                         params={"limit": 50, "cursor": page1["next_cursor"]}).json()
    blocks = page1["items"] + page2["items"]
    assert [b["seq"] for b in blocks] == list(range(12)) and page2["next_cursor"] is None
    assert blocks[0]["kind"] == "heading" and blocks[7]["text"] == fx.TELUGU
    assert blocks[7]["scripts"] == ["Telu"] and blocks[7]["language_guess"] == "te"

    listed = a.client.get(f"{API}/projects/{pid}/files").json()["items"]
    assert [x["id"] for x in listed] == [f["id"]]
    # Clients resume watching the newest extraction job after a reload.
    assert listed[0]["latest_job"]["id"] == job["id"] and listed[0]["latest_job"]["status"] == "succeeded"
    rerun = a.client.post(f"{API}/files/{f['id']}/extractions", headers=a.h()).json()
    assert a.client.get(f"{API}/files/{f['id']}").json()["latest_job"]["id"] == rerun["id"]
    # A second file gets its own job.
    other = _upload(a, pid, fx.python_docx_story(), name="second.docx").json()
    by_id = {x["id"]: x for x in a.client.get(f"{API}/projects/{pid}/files").json()["items"]}
    assert by_id[other["file"]["id"]]["latest_job"]["id"] == other["job"]["id"]
    assert by_id[f["id"]]["latest_job"]["id"] == rerun["id"]


def test_duplicate_upload_is_idempotent(make_actor, db):
    a = make_actor()
    pid = _project(a)
    data = fx.python_docx_story()  # python-docx embeds a timestamp, so build once
    first = _upload(a, pid, data)
    again = _upload(a, pid, data, name="renamed.docx")
    assert again.status_code == 200 and again.json()["duplicate"] is True
    assert again.json()["file"]["id"] == first.json()["file"]["id"]
    assert again.json()["job"]["id"] == first.json()["job"]["id"]
    assert db.scalar(select(text("count(*)")).select_from(StoredFile)) == 1
    assert db.scalar(select(text("count(*)")).select_from(Job)) == 1
    # The same bytes in another project are a separate original.
    other = _upload(a, _project(a), data)
    assert other.status_code == 202 and other.json()["file"]["id"] != first.json()["file"]["id"]


@pytest.mark.parametrize("builder,code", [
    (fx.docm_renamed, "upload.macro_enabled"),
    (fx.encrypted_ooxml, "upload.encrypted"),
    (fx.truncated, "upload.corrupt"),
    (fx.pdf_renamed, "upload.corrupt"),  # detected as PDF by content, but structurally broken
    (fx.encrypted_pdf, "upload.encrypted"),
    (fx.rtf_file, "upload.unsupported_type"),
    (fx.latin1_txt, "upload.unsupported_type"),
    (fx.binary_blob, "upload.unsupported_type"),
    (fx.zip_bomb, "upload.zip_bomb"),
    (lambda: b"", "upload.corrupt"),
])
def test_rejected_uploads_store_nothing(make_actor, db, builder, code):
    a = make_actor()
    pid = _project(a)
    r = _upload(a, pid, builder())
    assert r.status_code == 422 and r.json()["code"] == code, r.text
    assert r.headers["content-type"].startswith("application/problem+json")
    assert db.scalar(select(text("count(*)")).select_from(StoredFile)) == 0
    assert db.scalar(select(text("count(*)")).select_from(Job)) == 0
    tmp = get_store().temp_dir()
    assert not list(tmp.iterdir())  # spooled upload cleaned up


def test_too_large_upload(make_actor, monkeypatch):
    from framevault.core.config import get_settings
    a = make_actor()
    pid = _project(a)
    monkeypatch.setattr(get_settings(), "upload_max_bytes", 2048)
    r = _upload(a, pid, fx.python_docx_story())
    assert r.status_code == 413 and r.json()["code"] == "upload.too_large"
    assert not list(get_store().temp_dir().iterdir())


def test_stored_file_rows_and_blocks_are_immutable(make_actor, db):
    a = make_actor()
    fid = _upload(a, _project(a), fx.python_docx_story()).json()["file"]["id"]
    _drain()
    with pytest.raises(DBAPIError, match="immutable"):
        db.execute(update(StoredFile).where(StoredFile.id == fid).values(original_filename="x.docx"))
    db.rollback()
    with pytest.raises(DBAPIError, match="immutable"):
        db.execute(update(ExtractedBlock).values(text="rewritten"))
    db.rollback()
    with pytest.raises(Exception):  # write-once object store
        get_store().put_file(db.get(StoredFile, fid).storage_key, get_store().path(db.get(StoredFile, fid).storage_key))


def test_rerun_creates_new_run_and_keeps_old(make_actor):
    a = make_actor()
    fid = _upload(a, _project(a), fx.python_docx_story()).json()["file"]["id"]
    _drain()
    r1 = a.client.post(f"{API}/files/{fid}/extractions", headers=a.h(**{"Idempotency-Key": "rerun-0001"}))
    r2 = a.client.post(f"{API}/files/{fid}/extractions", headers=a.h(**{"Idempotency-Key": "rerun-0001"}))
    assert r1.status_code == 202 and r2.status_code == 200 and r1.json()["id"] == r2.json()["id"]
    _drain()
    runs = a.client.get(f"{API}/files/{fid}/extractions").json()["items"]
    assert len(runs) == 2 and all(r["status"] == "succeeded" for r in runs)
    assert runs[0]["id"] != runs[1]["id"]
    bad = a.client.post(f"{API}/files/{fid}/extractions", headers=a.h(**{"Idempotency-Key": "bad key!"}))
    assert bad.status_code == 400


def test_idempotency_key_reuse_for_other_file_is_rejected(make_actor):
    a = make_actor()
    pid = _project(a)
    assert _upload(a, pid, fx.simple_docx("one"), **{"Idempotency-Key": "upload-key-1"}).status_code == 202
    r = _upload(a, pid, fx.simple_docx("two"), **{"Idempotency-Key": "upload-key-1"})
    assert r.status_code == 409 and r.json()["code"] == "idempotency.key_reused"


def test_warnings_and_empty_document_needs_attention(make_actor):
    a = make_actor()
    pid = _project(a)
    tricky = _upload(a, pid, fx.tricky_docx()).json()
    empty = _upload(a, pid, fx.empty_docx()).json()
    _drain()
    run = a.client.get(f"{API}/files/{tricky['file']['id']}/extractions").json()["items"][0]
    assert run["status"] == "succeeded"
    assert {w["code"] for w in run["warnings"]} >= {"text_boxes", "tracked_changes", "footnotes"}
    ej = a.client.get(f"{API}/jobs/{empty['job']['id']}").json()
    assert ej["status"] == "needs_attention" and ej["error_code"] == "extraction.empty"
    # Retry is allowed from needs_attention; it is refused for a succeeded job.
    assert a.client.post(f"{API}/jobs/{empty['job']['id']}/retry", headers=a.h()).status_code == 202
    nr = a.client.post(f"{API}/jobs/{tricky['job']['id']}/retry", headers=a.h())
    assert nr.status_code == 409 and nr.json()["code"] == "job.not_retryable"


def test_worker_rejects_xxe_payload_without_reading_it(make_actor):
    a = make_actor()
    up = _upload(a, _project(a), fx.xxe_docx()).json()  # structurally a valid package
    _drain()
    j = a.client.get(f"{API}/jobs/{up['job']['id']}").json()
    assert j["status"] == "failed" and j["error_code"] == "upload.corrupt"
    run = a.client.get(f"{API}/files/{up['file']['id']}/extractions").json()["items"][0]
    assert run["status"] == "failed" and run["error_code"] == "upload.corrupt"


def test_download_original_is_audited(make_actor, db):
    a = make_actor()
    data = fx.python_docx_story()
    fid = _upload(a, _project(a), data, name="Kaalam draft.docx").json()["file"]["id"]
    r = a.client.get(f"{API}/files/{fid}/content")
    assert r.status_code == 200 and r.content == data
    assert r.headers["content-disposition"].startswith("attachment;")
    assert "Kaalam%20draft.docx" in r.headers["content-disposition"]
    assert r.headers["x-content-type-options"] == "nosniff"
    assert db.scalar(select(AuditEvent).where(AuditEvent.action == "file.downloaded")) is not None


def test_workspace_isolation_and_roles(make_actor, db):
    owner, stranger, viewer = make_actor("Owner"), make_actor("Stranger"), make_actor("Viewer")
    pid = _project(owner)
    up = _upload(owner, pid, fx.python_docx_story()).json()
    _drain()
    fid, jid = up["file"]["id"], up["job"]["id"]
    run_id = owner.client.get(f"{API}/files/{fid}/extractions").json()["items"][0]["id"]
    for path in (f"/files/{fid}", f"/files/{fid}/content", f"/files/{fid}/extractions",
                 f"/extractions/{run_id}/blocks", f"/jobs/{jid}", f"/projects/{pid}/files"):
        assert stranger.client.get(API + path).status_code == 404, path
    assert _upload(stranger, pid, fx.simple_docx("x")).status_code == 404

    db.add(WorkspaceMember(workspace_id=owner.workspace.id, user_id=viewer.user.id, role="viewer"))
    db.commit()
    ws = {"X-Workspace-ID": str(owner.workspace.id)}
    assert viewer.client.get(f"{API}/extractions/{run_id}/blocks", headers=ws).status_code == 200
    assert _upload(viewer, pid, fx.simple_docx("x"), **ws).status_code == 403
    assert viewer.client.post(f"{API}/files/{fid}/extractions", headers=viewer.h(**ws)).status_code == 403


def test_soft_deleted_project_hides_files(make_actor):
    a = make_actor()
    pid = _project(a)
    fid = _upload(a, pid, fx.simple_docx("hello")).json()["file"]["id"]
    d = a.client.request("DELETE", f"{API}/projects/{pid}", json={"confirm_title": "Kaalam"}, headers=a.h())
    assert d.status_code == 204
    assert a.client.get(f"{API}/files/{fid}").status_code == 404


def test_upload_requires_csrf(make_actor):
    a = make_actor()
    pid = _project(a)
    r = a.client.post(f"{API}/projects/{pid}/files", files={"file": ("s.docx", fx.simple_docx("x"), DOCX_MIME)})
    assert r.status_code == 403


# -- queue semantics (NFR-REL-1) ------------------------------------------

def test_crashed_worker_job_is_released_after_lease_expiry(make_actor, db):
    a = make_actor()
    jid = _upload(a, _project(a), fx.simple_docx("x")).json()["job"]["id"]
    from framevault.core.config import get_settings
    from framevault.jobs.queue import lease
    claimed = lease(db, "dead-worker", get_settings().job_lease_seconds)
    assert claimed is not None and str(claimed.id) == jid
    assert worker.run_once("w2") is None  # still leased by the dead worker
    db.execute(update(Job).where(Job.id == jid).values(lease_expires_at=datetime.now(UTC) - timedelta(seconds=1)))
    db.commit()
    assert str(worker.run_once("w2").id) == jid
    db.expire_all()
    job = db.get(Job, jid)
    assert job.status == "succeeded" and job.attempts == 2
    assert db.scalar(select(text("count(*)")).select_from(ExtractionRun)) == 1  # no duplicate work


def test_stale_worker_cannot_overwrite_after_losing_lease(make_actor, db):
    a = make_actor()
    jid = _upload(a, _project(a), fx.simple_docx("x")).json()["job"]["id"]

    def slow_handler(session, job):
        # While this handler "runs", its lease is stolen by another worker.
        with db.begin():
            db.execute(update(Job).where(Job.id == job.id).values(lease_owner="thief"))
        session.add(ExtractionRun(workspace_id=job.workspace_id, file_id=job.payload["file_id"],
                                  extractor_name="x", extractor_version="0", status="succeeded",
                                  started_at=datetime.now(UTC), finished_at=datetime.now(UTC)))
        return Outcome("succeeded")

    worker.run_once("w1", {"extract_text": slow_handler})
    db.expire_all()
    assert db.get(Job, jid).status == "running"  # untouched; thief still owns it
    assert db.scalar(select(text("count(*)")).select_from(ExtractionRun)) == 0  # handler writes rolled back


def test_unexpected_errors_retry_with_backoff_then_fail(make_actor, db):
    a = make_actor()
    jid = _upload(a, _project(a), fx.simple_docx("x")).json()["job"]["id"]

    def boom(session, job):
        raise RuntimeError("secret story text must not leak")

    for attempt in range(1, 4):
        assert worker.run_once("w", {"extract_text": boom}) is not None
        db.expire_all()
        job = db.get(Job, jid)
        assert job.attempts == attempt
        if attempt < 3:
            assert job.status == "queued" and job.run_after > datetime.now(UTC)
            db.execute(update(Job).where(Job.id == jid).values(run_after=datetime.now(UTC)))
            db.commit()
    assert job.status == "failed" and job.error_code == "internal"
    assert "secret" not in (job.error_detail or "")
    assert a.client.post(f"{API}/jobs/{jid}/retry", headers=a.h()).json()["status"] == "queued"
