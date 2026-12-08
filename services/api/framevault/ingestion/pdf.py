"""PDF stories with a text layer (D-018, FV-047, FV-066, FV-068).

* Encrypted PDFs are rejected unless they open with an empty user password
  (owner-password-only "protected" PDFs are common and readable).
* Page references are real here, unlike DOCX: every block records its page.
* Pages without text are reported. A PDF with no text at all is an image-only
  scan; it ends in ``needs_attention`` with an explanation, because OCR is not
  available yet (FV-069).
* JavaScript, attachments and links are never executed or fetched; their
  presence is reported as a warning.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from collections import Counter
from pathlib import Path

from framevault.ingestion.docx_extract import Block, Extraction, guess_language, scripts_of
from framevault.ingestion.docx_safety import DocumentRejected

PDF_MIME = "application/pdf"
_SENTENCE_END = re.compile(r"[.!?:\"'”’)\]]\s*$")

# pypdf logs a warning per malformed object; keep logs free of document details.
logging.getLogger("pypdf").setLevel(logging.ERROR)


def _open(path: Path):
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            try:
                opened = bool(reader.decrypt(""))
            except Exception:  # noqa: BLE001 - unsupported crypto is the same outcome
                opened = False
            if not opened:
                raise DocumentRejected("upload.encrypted",
                                       "The PDF is password-protected. Remove the password and upload again.")
        n = len(reader.pages)
    except DocumentRejected:
        raise
    except (PdfReadError, ValueError, KeyError, TypeError, OSError, RecursionError, AttributeError):
        raise DocumentRejected("upload.corrupt", "The PDF is damaged or incomplete.") from None
    return reader, n


def check_pdf(path: Path, max_pages: int) -> None:
    _, n = _open(path)
    if n == 0:
        raise DocumentRejected("upload.corrupt", "The PDF has no pages.")
    if n > max_pages:
        raise DocumentRejected("upload.zip_bomb", f"The PDF has more than {max_pages} pages.")


def page_paragraphs(text: str) -> list[str]:
    """Rebuild paragraphs from PDF lines.

    PDF text arrives as visual lines. A blank line always ends a paragraph. A
    line also ends one when it is clearly short (under 75% of the page's
    longest line) and ends like a sentence. Hyphenated line breaks are joined.
    """
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    width = max((len(ln) for ln in lines), default=0)
    paragraphs: list[str] = []
    current = ""
    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            if current:
                paragraphs.append(current)
            current = ""
            continue
        if current.endswith("-") and stripped[:1].islower():
            current = current[:-1] + stripped
        else:
            current = f"{current} {stripped}" if current else stripped
        if width and len(ln) < 0.75 * width and _SENTENCE_END.search(stripped):
            paragraphs.append(current)
            current = ""
    if current:
        paragraphs.append(current)
    return paragraphs


def _page_text(page) -> str:
    """Layout mode keeps vertical gaps as blank lines, which mark paragraphs; plain mode is the fallback."""
    for mode in ("layout", "plain"):
        try:
            return page.extract_text(extraction_mode=mode) or ""
        except Exception:  # noqa: BLE001 - one broken page must not lose the rest
            continue
    return ""


def _risky_features(reader) -> Counter[str]:
    flags: Counter[str] = Counter()
    try:
        root = reader.trailer["/Root"]
        names = root.get("/Names") or {}
        if "/JavaScript" in names or "/OpenAction" in root:
            flags["active_content"] += 1
        if "/EmbeddedFiles" in names:
            flags["attachments"] += 1
    except Exception:  # noqa: BLE001 - feature detection is best effort
        pass
    return flags


_WARNINGS = {
    "pages_without_text": "Some pages have no text layer (they may be scanned images). Their content was not extracted.",
    "active_content": "The PDF contains scripts or automatic actions. They were ignored and never run.",
    "attachments": "The PDF has file attachments. They were not opened or extracted.",
}


def extract_pdf(path: Path, max_pages: int) -> Extraction:
    reader, n = _open(path)
    if n > max_pages:
        raise DocumentRejected("upload.zip_bomb", f"The PDF has more than {max_pages} pages.")
    flags = _risky_features(reader)
    blocks: list[Block] = []
    empty_pages: list[int] = []
    paragraph_index = 0
    for page_no in range(1, n + 1):
        raw_page = _page_text(reader.pages[page_no - 1])
        if not raw_page.strip():
            empty_pages.append(page_no)
            continue
        for raw in page_paragraphs(raw_page):
            text = unicodedata.normalize("NFC", raw)
            scripts = scripts_of(text)
            blocks.append(Block(seq=len(blocks), paragraph_index=paragraph_index, kind="paragraph", style_name=None,
                                text=text, scripts=scripts, language_guess=guess_language(scripts), table_ref=None,
                                page_number=page_no, original_text=raw if raw != text else None))
            paragraph_index += 1
    if empty_pages and blocks:
        flags["pages_without_text"] = len(empty_pages)
    warnings = [{"code": c, "message": m, "count": flags[c]} for c, m in _WARNINGS.items() if flags[c]]
    if empty_pages and blocks:
        warnings[[w["code"] for w in warnings].index("pages_without_text")]["pages"] = empty_pages[:200]
    stats = {
        "blocks": len(blocks), "paragraphs": paragraph_index, "empty_paragraphs": 0, "tables": 0,
        "pages": n, "pages_without_text": len(empty_pages), "image_only": not blocks,
        "characters": sum(b.char_count for b in blocks), "kinds": dict(Counter(b.kind for b in blocks)),
        "scripts": dict(Counter(s for b in blocks for s in b.scripts)), "provenance": "page",
    }
    return Extraction(blocks=blocks, warnings=warnings, stats=stats)
