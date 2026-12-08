"""Story file formats (D-018). Detection is by content, never by file extension.

Adding a format (RTF is the next candidate) means adding one ``Format`` entry
with its own check and extract functions, plus fixtures and tests.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from framevault.core.config import Settings
from framevault.ingestion.docx_extract import Extraction, extract_docx
from framevault.ingestion.docx_safety import OLE_MAGIC, DOCX_MIME, DocumentRejected, Limits, check_docx
from framevault.ingestion.pdf import PDF_MIME, check_pdf, extract_pdf
from framevault.ingestion.plain_text import TXT_MIME, check_txt, decode_text, extract_txt


@dataclass(frozen=True)
class Format:
    name: str
    mime: str
    extension: str
    check: Callable[[Path, Settings], None]
    extract: Callable[[Path, Settings], Extraction]


def _limits(s: Settings) -> Limits:
    return Limits(s.upload_max_uncompressed_bytes, s.upload_max_zip_entries, s.upload_max_compression_ratio)


FORMATS: dict[str, Format] = {
    "docx": Format("docx", DOCX_MIME, "docx", lambda p, s: check_docx(p, _limits(s)),
                   lambda p, s: extract_docx(p, _limits(s))),
    "pdf": Format("pdf", PDF_MIME, "pdf", lambda p, s: check_pdf(p, s.upload_max_pdf_pages),
                  lambda p, s: extract_pdf(p, s.upload_max_pdf_pages)),
    "txt": Format("txt", TXT_MIME, "txt", lambda p, s: check_txt(p), lambda p, s: extract_txt(p)),
}


def detect(path: Path) -> str:
    """Return the format name, or raise ``DocumentRejected`` with a specific reason."""
    with open(path, "rb") as f:
        head = f.read(1024)
    if head.startswith(b"PK\x03\x04") or head.startswith(OLE_MAGIC):
        return "docx"  # check_docx explains encrypted, legacy .doc and non-Word archives
    if head.lstrip(b"\x00\t\n\r ").startswith(b"%PDF-") or b"%PDF-" in head[:1024]:
        return "pdf"
    if head.startswith(b"{\\rtf"):
        raise DocumentRejected("upload.unsupported_type", "RTF files are not supported yet. Save as .docx or .txt.")
    if decode_text(path.read_bytes()) is not None:
        return "txt"
    raise DocumentRejected("upload.unsupported_type",
                           "The file content is not a Word document, a PDF or UTF-8 plain text.")


def check(path: Path, settings: Settings) -> str:
    kind = detect(path)
    FORMATS[kind].check(path, settings)
    return kind


def extract(path: Path, kind: str, settings: Settings) -> Extraction:
    return FORMATS[kind].extract(path, settings)
