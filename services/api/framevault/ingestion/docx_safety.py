"""DOCX safety checks (FR-ING-1..4, threat T5).

The checks read only the ZIP central directory, so nothing is decompressed
before the limits are known to hold. Declared sizes can lie, so the extractor
also enforces the uncompressed limit while it actually reads (``read_member``).
"""

from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path

OLE_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
ZIP_MAGICS = (b"PK\x03\x04",)
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
REQUIRED_PARTS = ("[Content_Types].xml", "word/document.xml")
_MIN_RATIO_CHECK_BYTES = 1024 * 1024  # small parts compress very well legitimately


@dataclass(frozen=True)
class Limits:
    max_uncompressed: int
    max_entries: int
    max_ratio: int


class DocumentRejected(Exception):
    """The file is not an acceptable story document. ``code`` is a stable API error code."""

    TITLES = {
        "upload.unsupported_type": "Only Word (.docx), PDF and plain-text (.txt) files are supported",
        "upload.macro_enabled": "Macro-enabled documents are not accepted",
        "upload.encrypted": "Password-protected documents are not accepted",
        "upload.corrupt": "The document is damaged or incomplete",
        "upload.zip_bomb": "The document exceeds the safe size limits",
    }

    def __init__(self, code: str, detail: str):
        super().__init__(code)
        self.code = code
        self.title = self.TITLES[code]
        self.detail = detail


DocxRejected = DocumentRejected  # historical name


def _sniff(head: bytes) -> str:
    if head.startswith(ZIP_MAGICS):
        return "zip"
    if head.startswith(OLE_MAGIC):
        return "ole"
    if head.startswith(b"%PDF"):
        return "pdf"
    if head.startswith(b"{\\rtf"):
        return "rtf"
    return "unknown"


def _ole_is_encrypted_ooxml(path: Path) -> bool:
    # Encrypted OOXML is an OLE container holding an "EncryptionInfo" stream.
    # Directory entry names are UTF-16LE; a byte search is enough to tell it
    # apart from a legacy binary .doc, which is rejected either way.
    needle = "EncryptionInfo".encode("utf-16-le")
    with open(path, "rb") as f:
        return needle in f.read(4 * 1024 * 1024)


def check_docx(path: Path, limits: Limits) -> None:
    """Raise ``DocxRejected`` unless ``path`` is a structurally safe DOCX."""
    with open(path, "rb") as f:
        head = f.read(8)
    kind = _sniff(head)
    if kind == "ole":
        if _ole_is_encrypted_ooxml(path):
            raise DocxRejected("upload.encrypted", "The document is encrypted. Remove the password and upload again.")
        raise DocxRejected("upload.unsupported_type", "Legacy .doc files are not supported. Save as .docx first.")
    if kind != "zip":
        raise DocxRejected("upload.unsupported_type", "The file content is not a Word document (.docx).")

    try:
        with zipfile.ZipFile(path) as zf:
            infos = zf.infolist()
    except (zipfile.BadZipFile, zipfile.LargeZipFile, OSError, ValueError):
        raise DocxRejected("upload.corrupt", "The file is not a readable .docx archive.") from None

    if len(infos) > limits.max_entries:
        raise DocxRejected("upload.zip_bomb", "The document contains too many internal parts.")
    total = 0
    for info in infos:
        if info.flag_bits & 0x1:
            raise DocxRejected("upload.encrypted", "The document archive is encrypted.")
        total += info.file_size
        if (info.file_size > _MIN_RATIO_CHECK_BYTES and
                info.file_size > limits.max_ratio * max(info.compress_size, 1)):
            raise DocxRejected("upload.zip_bomb", "A part of the document has an unsafe compression ratio.")
    if total > limits.max_uncompressed:
        raise DocxRejected("upload.zip_bomb", "The document is too large when uncompressed.")

    names = {i.filename for i in infos}
    lower = {n.lower() for n in names}
    if any(n.endswith("vbaproject.bin") or n.endswith("vbadata.xml") for n in lower):
        raise DocxRejected("upload.macro_enabled", "The document contains macros (.docm). Save it as a plain .docx.")
    if "[Content_Types].xml" in names:
        with zipfile.ZipFile(path) as zf:
            ct = read_member(zf, "[Content_Types].xml", 1024 * 1024)
        if b"macroEnabled" in ct:
            raise DocxRejected("upload.macro_enabled", "The document is macro-enabled. Save it as a plain .docx.")
        if b"wordprocessingml.document.main+xml" not in ct and b"wordprocessingml.template.main+xml" not in ct:
            raise DocxRejected("upload.unsupported_type",
                               "The archive is an Office file but not a Word document.")
    for part in REQUIRED_PARTS:
        if part not in names:
            raise DocxRejected("upload.corrupt" if names & {"word/document.xml", "[Content_Types].xml"}
                               else "upload.unsupported_type",
                               "The archive is missing parts every Word document has.")


def read_member(zf: zipfile.ZipFile, name: str, limit: int) -> bytes:
    """Read one archive member, aborting as soon as ``limit`` bytes are exceeded."""
    chunks: list[bytes] = []
    size = 0
    try:
        with zf.open(name) as fh:
            while True:
                chunk = fh.read(64 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > limit:
                    raise DocxRejected("upload.zip_bomb", "A part of the document is too large when uncompressed.")
                chunks.append(chunk)
    except (zipfile.BadZipFile, EOFError, OSError, ValueError, RuntimeError, NotImplementedError, KeyError):
        raise DocxRejected("upload.corrupt", "A part of the document could not be read.") from None
    return b"".join(chunks)
