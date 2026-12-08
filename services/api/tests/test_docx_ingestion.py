"""M3 unit tests: DOCX safety checks and reading-order extraction (FR-ING-2..8)."""

from __future__ import annotations

from pathlib import Path

import pytest

from framevault.ingestion.docx_extract import extract_docx, guess_language, scripts_of
from framevault.ingestion.docx_safety import DocxRejected, Limits, check_docx
from tests import docx_fixtures as fx

LIMITS = Limits(max_uncompressed=200 * 1024 * 1024, max_entries=10_000, max_ratio=100)


def _write(tmp_path: Path, data: bytes) -> Path:
    path = tmp_path / "upload.bin"
    path.write_bytes(data)
    return path


def _extract(tmp_path: Path, data: bytes, limits: Limits = LIMITS):
    path = _write(tmp_path, data)
    check_docx(path, limits)
    return extract_docx(path, limits)


@pytest.mark.parametrize("builder,code", [
    (fx.docm_renamed, "upload.macro_enabled"),
    (fx.vba_part_only, "upload.macro_enabled"),
    (fx.encrypted_ooxml, "upload.encrypted"),
    (fx.legacy_doc, "upload.unsupported_type"),
    (fx.truncated, "upload.corrupt"),
    (fx.pdf_renamed, "upload.unsupported_type"),
    (fx.zip_bomb, "upload.zip_bomb"),
    (fx.zip_without_docx_parts, "upload.unsupported_type"),
    (lambda: b"just some text", "upload.unsupported_type"),
])
def test_malicious_and_malformed_files_rejected(tmp_path, builder, code):
    with pytest.raises(DocxRejected) as e:
        check_docx(_write(tmp_path, builder()), LIMITS)
    assert e.value.code == code


def test_declared_uncompressed_and_entry_limits(tmp_path):
    path = _write(tmp_path, fx.python_docx_story())
    check_docx(path, LIMITS)
    with pytest.raises(DocxRejected, match="zip_bomb"):
        check_docx(path, Limits(max_uncompressed=1024, max_entries=10_000, max_ratio=100))
    with pytest.raises(DocxRejected, match="zip_bomb"):
        check_docx(path, Limits(max_uncompressed=10**9, max_entries=3, max_ratio=100))


def test_actual_decompression_is_capped_even_if_checks_pass(tmp_path):
    # Simulates lying size headers: the extractor's own read budget still stops it.
    data = fx.raw_docx(fx.p("x" * 50_000))
    path = _write(tmp_path, data)
    with pytest.raises(DocxRejected, match="zip_bomb"):
        extract_docx(path, Limits(max_uncompressed=10_000, max_entries=10_000, max_ratio=100))


def test_python_docx_story_reading_order_and_kinds(tmp_path):
    ex = _extract(tmp_path, fx.python_docx_story())
    texts = [b.text for b in ex.blocks]
    assert texts == ["The Last Train",
                     "Rain hammered the platform as Ramu ran for the last train.",
                     "Grab the umbrella", "Find the ticket",
                     "Character", "Note", "Ramu", fx.TELUGU,
                     "Chapter Two", fx.HINDI, fx.MIXED, "Café au lait"]
    kinds = [b.kind for b in ex.blocks]
    assert kinds == ["heading", "paragraph", "list_item", "list_item"] + ["table_cell"] * 4 + \
        ["heading", "paragraph", "paragraph", "paragraph"]
    assert [b.seq for b in ex.blocks] == list(range(len(ex.blocks)))
    # paragraph_index counts the skipped empty paragraph, so provenance points at the real paragraph.
    assert ex.blocks[1].paragraph_index == 1 and ex.blocks[2].paragraph_index == 3
    assert ex.blocks[7].table_ref == {"table": 0, "row": 1, "col": 1, "depth": 0}
    assert ex.blocks[0].style_name == "heading 1"  # Word stores built-in names in lower case
    assert ex.stats["empty_paragraphs"] == 1 and ex.stats["tables"] == 1
    assert ex.stats["provenance"] == "paragraph"
    assert ex.warnings == []


def test_scripts_and_language_guesses(tmp_path):
    ex = _extract(tmp_path, fx.python_docx_story())
    by_text = {b.text: b for b in ex.blocks}
    assert by_text[fx.TELUGU].scripts == ["Telu"] and by_text[fx.TELUGU].language_guess == "te"
    assert by_text[fx.HINDI].scripts == ["Deva"] and by_text[fx.HINDI].language_guess == "hi"
    assert by_text[fx.MIXED].scripts == ["Latn", "Telu"] and by_text[fx.MIXED].language_guess is None
    # Latin is ambiguous (English or romanized Telugu/Hindi), so no guess is made.
    assert by_text["The Last Train"].language_guess is None


def test_nfc_normalization(tmp_path):
    ex = _extract(tmp_path, fx.python_docx_story())
    assert ex.blocks[-1].text == "Café au lait" and ex.blocks[-1].char_count == 12


def test_unread_content_produces_warnings_not_silence(tmp_path):
    ex = _extract(tmp_path, fx.tricky_docx())
    texts = [b.text for b in ex.blocks]
    assert texts == ["Opening line.", "Kept inserted text.", "Before box.", "Inside a content control.",
                     "Tab\tand\nbreak"]
    assert not any("Secret" in t for t in texts)
    codes = {w["code"]: w["count"] for w in ex.warnings}
    assert set(codes) == {"tracked_changes", "text_boxes", "footnotes", "comments", "headers_footers",
                          "external_relationships"}
    assert codes["footnotes"] == 1  # the separator note is not counted
    assert codes["text_boxes"] == 1  # mc:Fallback duplicate is not double-counted
    assert codes["external_relationships"] == 1  # hyperlinks are normal and not flagged


def test_nested_tables_keep_document_order(tmp_path):
    ex = _extract(tmp_path, fx.nested_table_docx())
    assert [b.text for b in ex.blocks] == ["before", "a1", "b1", "inner", "a2", "b2", "after"]
    assert ex.blocks[3].table_ref == {"table": 1, "row": 0, "col": 0, "depth": 1}
    assert ex.blocks[4].table_ref == {"table": 0, "row": 1, "col": 0, "depth": 0}


def test_dtd_and_entities_are_refused(tmp_path):
    with pytest.raises(DocxRejected, match="corrupt"):
        _extract(tmp_path, fx.xxe_docx())


def test_broken_xml_is_corrupt(tmp_path):
    with pytest.raises(DocxRejected, match="corrupt"):
        _extract(tmp_path, fx.broken_xml())


def test_empty_document_has_no_blocks(tmp_path):
    ex = _extract(tmp_path, fx.empty_docx())
    assert ex.blocks == [] and ex.stats["empty_paragraphs"] == 2


def test_scripts_of_ignores_digits_and_punctuation():
    assert scripts_of("123 ... !!") == []
    assert scripts_of("ok") == ["Latn"]
    assert guess_language([]) is None
