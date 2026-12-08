"""D-018: PDF and TXT ingestion (FV-047, FV-048, FV-066, FV-068), detection by content."""

from __future__ import annotations

from pathlib import Path

import pytest

from framevault.core.config import get_settings
from framevault.ingestion import formats
from framevault.ingestion.docx_safety import DocumentRejected
from framevault.ingestion.pdf import page_paragraphs
from framevault.ingestion.plain_text import split_paragraphs
from framevault.jobs import worker
from tests import docx_fixtures as fx

API = "/api/v1"


def _path(tmp_path: Path, data: bytes, name: str = "upload.bin") -> Path:
    p = tmp_path / name
    p.write_bytes(data)
    return p


@pytest.mark.parametrize("builder,kind", [
    (fx.python_docx_story, "docx"), (fx.text_pdf, "pdf"), (fx.story_txt, "txt"),
    (lambda: fx.story_txt("utf-8-sig"), "txt"), (lambda: fx.story_txt("utf-16"), "txt"),
])
def test_detection_is_by_content_not_extension(tmp_path, builder, kind):
    # Every file is named .docx on purpose: the extension is ignored.
    assert formats.check(_path(tmp_path, builder(), "story.docx"), get_settings()) == kind


@pytest.mark.parametrize("builder,code", [
    (fx.encrypted_pdf, "upload.encrypted"), (fx.truncated_pdf, "upload.corrupt"),
    (fx.latin1_txt, "upload.unsupported_type"), (fx.binary_blob, "upload.unsupported_type"),
    (fx.rtf_file, "upload.unsupported_type"),
])
def test_rejections(tmp_path, builder, code):
    with pytest.raises(DocumentRejected) as e:
        formats.check(_path(tmp_path, builder()), get_settings())
    assert e.value.code == code


def test_pdf_page_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(get_settings(), "upload_max_pdf_pages", 1)
    with pytest.raises(DocumentRejected, match="zip_bomb"):
        formats.check(_path(tmp_path, fx.text_pdf()), get_settings())


def test_pdf_extraction_has_real_page_numbers(tmp_path):
    ex = formats.extract(_path(tmp_path, fx.text_pdf()), "pdf", get_settings())
    assert [(b.page_number, b.text) for b in ex.blocks] == [
        (1, "The Last Train"),
        (1, "Rain hammered the platform as Ramu ran for the last train, his ticket soaked through and "
            "his heart louder than the engine."),
        (1, "He did not look back."),
        (2, "Chapter Two"),
        (2, "Sita waited at the far end of the line."),
    ]
    assert [b.paragraph_index for b in ex.blocks] == list(range(5))
    assert ex.stats["provenance"] == "page" and ex.stats["pages"] == 2 and ex.warnings == []


def test_owner_password_only_pdf_is_readable(tmp_path):
    path = _path(tmp_path, fx.owner_only_protected_pdf())
    assert formats.check(path, get_settings()) == "pdf"
    assert len(formats.extract(path, "pdf", get_settings()).blocks) == 5


def test_pdf_pages_without_text_are_reported(tmp_path):
    ex = formats.extract(_path(tmp_path, fx.pdf_with_blank_page()), "pdf", get_settings())
    assert {b.page_number for b in ex.blocks} == {1, 3}
    w = {w["code"]: w for w in ex.warnings}["pages_without_text"]
    assert w["count"] == 1 and w["pages"] == [2]


def test_image_only_pdf_is_flagged(tmp_path):
    ex = formats.extract(_path(tmp_path, fx.image_only_pdf()), "pdf", get_settings())
    assert ex.blocks == [] and ex.stats["image_only"] is True


def test_pdf_paragraph_rebuilding():
    text = "A long line of prose that keeps going and going\nand ends here.\nShort one.\nNext para-\ngraph text"
    assert page_paragraphs(text) == ["A long line of prose that keeps going and going and ends here.",
                                     "Short one.", "Next paragraph text"]


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16"])
def test_txt_extraction(tmp_path, encoding):
    ex = formats.extract(_path(tmp_path, fx.story_txt(encoding)), "txt", get_settings())
    texts = [b.text for b in ex.blocks]
    assert texts == ["The Last Train",
                     "Rain hammered the platform as Ramu ran for the last train.\nHis ticket was soaked through.",
                     fx.TELUGU, fx.HINDI, "Café au lait"]
    assert ex.blocks[2].language_guess == "te" and ex.blocks[3].language_guess == "hi"
    # Original (pre-NFC) text is kept separately when normalization changed it (audit C3).
    assert ex.blocks[4].original_text == "Café au lait" and ex.blocks[0].original_text is None
    assert all(b.page_number is None for b in ex.blocks)


def test_txt_without_blank_lines_splits_per_line():
    assert split_paragraphs("one\ntwo\r\nthree") == ["one", "two", "three"]


# -- end to end ------------------------------------------------------------

def _project(actor) -> str:
    return actor.client.post(f"{API}/projects", json={"title": "Formats"}, headers=actor.h()).json()["id"]


def _upload(actor, pid, data, name, mime):
    return actor.client.post(f"{API}/projects/{pid}/files", files={"file": (name, data, mime)}, headers=actor.h())


def _drain():
    while worker.run_once("t") is not None:
        pass


def test_pdf_and_txt_end_to_end(make_actor):
    a = make_actor()
    pid = _project(a)
    pdf = _upload(a, pid, fx.text_pdf(), "train.pdf", "application/pdf").json()
    txt = _upload(a, pid, fx.story_txt(), "train.txt", "text/plain").json()
    scan = _upload(a, pid, fx.image_only_pdf(), "scan.pdf", "application/pdf").json()
    assert (pdf["file"]["detected_type"], txt["file"]["detected_type"]) == ("pdf", "txt")
    _drain()

    run = a.client.get(f"{API}/files/{pdf['file']['id']}/extractions").json()["items"][0]
    assert run["provenance"] == "page" and run["extractor_name"] == "framevault-pdf"
    blocks = a.client.get(f"{API}/extractions/{run['id']}/blocks").json()["items"]
    assert blocks[-1]["page_number"] == 2

    trun = a.client.get(f"{API}/files/{txt['file']['id']}/extractions").json()["items"][0]
    assert trun["provenance"] == "paragraph" and trun["status"] == "succeeded"

    job = a.client.get(f"{API}/jobs/{scan['job']['id']}").json()
    assert job["status"] == "needs_attention" and job["error_code"] == "extraction.image_only"
    assert "OCR" in job["error_detail"]
    assert job["started_at"] and job["finished_at"]

    dl = a.client.get(f"{API}/files/{pdf['file']['id']}/content")
    assert dl.headers["content-type"] == "application/pdf" and dl.content == fx.text_pdf()
