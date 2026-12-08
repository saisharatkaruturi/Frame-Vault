"""Plain-text (.txt) stories (D-018).

Accepted encodings are UTF-8 (with or without BOM) and UTF-16 with a BOM.
Anything else is rejected with an explanation instead of being guessed, so
Telugu and Hindi text is never silently mis-decoded.
"""

from __future__ import annotations

import codecs
import re
import unicodedata
from pathlib import Path

from framevault.ingestion.docx_extract import Block, Extraction, guess_language, scripts_of
from framevault.ingestion.docx_safety import DocumentRejected

TXT_MIME = "text/plain; charset=utf-8"
_DISALLOWED_CONTROL = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f]")


def decode_text(data: bytes) -> str | None:
    """Return the decoded text, or None if this is not acceptable plain text."""
    if data.startswith(codecs.BOM_UTF8):
        data, enc = data[3:], "utf-8"
    elif data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        enc = "utf-16"
    else:
        enc = "utf-8"
    try:
        text = data.decode(enc)
    except UnicodeDecodeError:
        return None
    if _DISALLOWED_CONTROL.search(text):
        return None  # binary content, not prose
    return text


def check_txt(path: Path) -> None:
    if decode_text(path.read_bytes()) is None:
        raise DocumentRejected("upload.unsupported_type",
                               "Text files must be UTF-8 or UTF-16 encoded. Re-save the file as UTF-8 and upload again.")


def split_paragraphs(text: str) -> list[str]:
    """Blank lines separate paragraphs. A file without blank lines has one paragraph per line."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\f", "\n\n")
    if re.search(r"\n[ \t]*\n", text):
        chunks = re.split(r"\n[ \t]*\n", text)
    else:
        chunks = text.split("\n")
    return [c.strip("\n") for c in chunks]


def extract_txt(path: Path) -> Extraction:
    text = decode_text(path.read_bytes())
    if text is None:
        raise DocumentRejected("upload.unsupported_type", "Text files must be UTF-8 or UTF-16 encoded.")
    blocks: list[Block] = []
    empty = 0
    paragraphs = split_paragraphs(text)
    for index, raw in enumerate(paragraphs):
        norm = unicodedata.normalize("NFC", raw)
        if not norm.strip():
            empty += 1
            continue
        scripts = scripts_of(norm)
        blocks.append(Block(seq=len(blocks), paragraph_index=index, kind="paragraph", style_name=None, text=norm,
                            scripts=scripts, language_guess=guess_language(scripts), table_ref=None,
                            original_text=raw if raw != norm else None))
    return Extraction(blocks=blocks, warnings=[], stats=_stats(blocks, len(paragraphs), empty))


def _stats(blocks: list[Block], paragraphs: int, empty: int) -> dict:
    from collections import Counter
    return {
        "blocks": len(blocks), "paragraphs": paragraphs, "empty_paragraphs": empty, "tables": 0,
        "characters": sum(b.char_count for b in blocks), "kinds": dict(Counter(b.kind for b in blocks)),
        "scripts": dict(Counter(s for b in blocks for s in b.scripts)), "provenance": "paragraph",
    }
