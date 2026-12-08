"""Reading-order DOCX extraction with paragraph provenance (FR-ING-6..8).

Parses the OOXML directly with a hardened lxml parser (no DTDs, no entity
resolution, no network). Paragraphs and table cells are emitted in the order
they appear in the body. Content this extractor does not read produces a
warning instead of being dropped silently. Page numbers do not exist in DOCX,
so provenance is the paragraph index (FR-ING-7).
"""

from __future__ import annotations

import re
import unicodedata
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from lxml import etree

from framevault.ingestion.docx_safety import DocxRejected, Limits, read_member

EXTRACTOR_NAME = "framevault-docx"
EXTRACTOR_VERSION = "1.1.0"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
HYPERLINK_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"


def _w(tag: str) -> str:
    return f"{{{W}}}{tag}"


T, TAB, BR, CR, P, TBL, TR, TC = (_w(x) for x in ("t", "tab", "br", "cr", "p", "tbl", "tr", "tc"))
NO_BREAK_HYPHEN = _w("noBreakHyphen")
DELETED = {_w("del"), _w("moveFrom")}
INSERTED = {_w("ins"), _w("moveTo")}
TEXTBOX = _w("txbxContent")
EMBEDDED = {_w("object"), _w("altChunk")}
MC_ALT, MC_CHOICE, MC_FALLBACK = f"{{{MC}}}AlternateContent", f"{{{MC}}}Choice", f"{{{MC}}}Fallback"
SKIP_IN_PARAGRAPH = {_w("pPr"), _w("rPr"), _w("delText"), _w("instrText")}

# ISO 15924 codes for the scripts FrameVault cares about (NFR-I18N).
_SCRIPT_RANGES: list[tuple[int, int, str]] = [
    (0x0041, 0x005A, "Latn"), (0x0061, 0x007A, "Latn"), (0x00C0, 0x024F, "Latn"), (0x1E00, 0x1EFF, "Latn"),
    (0x0900, 0x097F, "Deva"), (0xA8E0, 0xA8FF, "Deva"), (0x0980, 0x09FF, "Beng"), (0x0A00, 0x0A7F, "Guru"),
    (0x0A80, 0x0AFF, "Gujr"), (0x0B00, 0x0B7F, "Orya"), (0x0B80, 0x0BFF, "Taml"), (0x0C00, 0x0C7F, "Telu"),
    (0x0C80, 0x0CFF, "Knda"), (0x0D00, 0x0D7F, "Mlym"), (0x0600, 0x06FF, "Arab"), (0x0400, 0x04FF, "Cyrl"),
]
# Single-script guesses only. Latin is left unguessed: it may be English or
# romanized Telugu/Hindi, which a character test cannot tell apart.
_SCRIPT_LANGUAGE = {"Telu": "te", "Deva": "hi", "Taml": "ta", "Knda": "kn", "Mlym": "ml", "Beng": "bn",
                    "Gujr": "gu", "Guru": "pa", "Orya": "or"}
_HEADING_STYLE = re.compile(r"^(heading\s*\d|title|subtitle)$", re.I)
_LIST_STYLE = re.compile(r"list", re.I)


def scripts_of(text: str) -> list[str]:
    found: set[str] = set()
    for ch in text:
        cat = unicodedata.category(ch)
        if cat[0] not in "LM":
            continue
        cp = ord(ch)
        for lo, hi, code in _SCRIPT_RANGES:
            if lo <= cp <= hi:
                found.add(code)
                break
        else:
            if cat[0] == "L":
                found.add("Zzzz")
    return sorted(found)


def guess_language(scripts: list[str]) -> str | None:
    return _SCRIPT_LANGUAGE.get(scripts[0]) if len(scripts) == 1 else None


def _parser() -> etree.XMLParser:
    return etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False, dtd_validation=False,
                           huge_tree=False, remove_comments=True, remove_pis=True)


@dataclass
class Block:
    seq: int
    paragraph_index: int
    kind: str
    style_name: str | None
    text: str
    scripts: list[str]
    language_guess: str | None
    table_ref: dict[str, int] | None
    page_number: int | None = None  # PDF only; DOCX has no fixed pages
    original_text: str | None = None  # pre-NFC text, only when it differs

    @property
    def char_count(self) -> int:
        return len(self.text)


@dataclass
class Extraction:
    blocks: list[Block] = field(default_factory=list)
    warnings: list[dict[str, Any]] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)


class _Budget:
    def __init__(self, limit: int):
        self.remaining = limit

    def read(self, zf: zipfile.ZipFile, name: str) -> bytes:
        data = read_member(zf, name, self.remaining)
        self.remaining -= len(data)
        return data


def _parse(data: bytes) -> etree._Element:
    try:
        root = etree.fromstring(data, _parser())
    except etree.XMLSyntaxError:
        raise DocxRejected("upload.corrupt", "The document's XML is damaged.") from None
    # Word never writes DTDs. Refusing them rules out entity tricks (XXE, billion laughs).
    if root.getroottree().docinfo.doctype:
        raise DocxRejected("upload.corrupt", "The document contains unsupported XML declarations.")
    return root


class _Walker:
    def __init__(self, styles: dict[str, tuple[str, bool]]):
        self.styles = styles
        self.blocks: list[Block] = []
        self.paragraph_index = 0
        self.empty_paragraphs = 0
        self.tables = 0
        self.flags: Counter[str] = Counter()

    # -- block level -------------------------------------------------------
    def walk(self, parent: etree._Element, table_ref: dict[str, int] | None) -> None:
        for child in parent:
            tag = child.tag
            if tag == P:
                self.paragraph(child, table_ref)
            elif tag == TBL:
                self.table(child, table_ref)
            elif tag in DELETED:
                self.flags["tracked_changes"] += 1
            elif tag in INSERTED:
                self.flags["tracked_changes"] += 1
                self.walk(child, table_ref)
            elif tag in EMBEDDED:
                self.flags["embedded_content"] += 1
            elif tag == MC_ALT:
                branch = child.find(MC_CHOICE)
                if branch is None:
                    branch = child.find(MC_FALLBACK)
                if branch is not None:
                    self.walk(branch, table_ref)
            elif tag in (_w("sdt"), _w("sdtContent"), _w("customXml"), _w("smartTag")):
                self.walk(child, table_ref)

    def table(self, tbl: etree._Element, outer: dict[str, int] | None) -> None:
        index = self.tables
        self.tables += 1
        depth = 0 if outer is None else outer["depth"] + 1
        for r, tr in enumerate(tbl.iterchildren(TR)):
            for c, tc in enumerate(tr.iterchildren(TC)):
                self.walk(tc, {"table": index, "row": r, "col": c, "depth": depth})

    # -- paragraph level ---------------------------------------------------
    def _text(self, el: etree._Element, out: list[str]) -> None:
        for child in el:
            tag = child.tag
            if tag == T:
                out.append(child.text or "")
            elif tag == TAB:
                out.append("\t")
            elif tag in (BR, CR):
                out.append("\n")
            elif tag == NO_BREAK_HYPHEN:
                out.append("‑")
            elif tag in SKIP_IN_PARAGRAPH:
                continue
            elif tag in DELETED:
                self.flags["tracked_changes"] += 1
            elif tag == TEXTBOX:
                if "".join(child.itertext()).strip():
                    self.flags["text_boxes"] += 1
            elif tag in EMBEDDED:
                self.flags["embedded_content"] += 1
            elif tag == MC_FALLBACK:
                continue  # duplicate rendering of the preceding mc:Choice
            else:
                if tag in INSERTED:
                    self.flags["tracked_changes"] += 1
                self._text(child, out)

    def paragraph(self, p: etree._Element, table_ref: dict[str, int] | None) -> None:
        index = self.paragraph_index
        self.paragraph_index += 1
        parts: list[str] = []
        self._text(p, parts)
        raw = "".join(parts)
        text = unicodedata.normalize("NFC", raw)
        if not text.strip():
            self.empty_paragraphs += 1
            return
        ppr = p.find(_w("pPr"))
        style_id = None
        outline = False
        numbered = False
        if ppr is not None:
            ps = ppr.find(_w("pStyle"))
            style_id = ps.get(_w("val")) if ps is not None else None
            ol = ppr.find(_w("outlineLvl"))
            outline = ol is not None and ol.get(_w("val"), "9") != "9"
            numbered = ppr.find(_w("numPr")) is not None
        style_name, style_outline = self.styles.get(style_id or "", (style_id, False))
        if table_ref is not None:
            kind = "table_cell"
        elif outline or style_outline or (style_name and _HEADING_STYLE.match(style_name)):
            kind = "heading"
        elif numbered or (style_name and _LIST_STYLE.search(style_name)):
            kind = "list_item"
        else:
            kind = "paragraph"
        scripts = scripts_of(text)
        self.blocks.append(Block(
            seq=len(self.blocks), paragraph_index=index, kind=kind, style_name=style_name, text=text,
            scripts=scripts, language_guess=guess_language(scripts), table_ref=table_ref,
            original_text=raw if raw != text else None,
        ))


def _styles(zf: zipfile.ZipFile, names: set[str], budget: _Budget) -> dict[str, tuple[str, bool]]:
    if "word/styles.xml" not in names:
        return {}
    root = _parse(budget.read(zf, "word/styles.xml"))
    out: dict[str, tuple[str, bool]] = {}
    for st in root.iterchildren(_w("style")):
        sid = st.get(_w("styleId"))
        name_el = st.find(_w("name"))
        if not sid:
            continue
        ol = st.find(f"{_w('pPr')}/{_w('outlineLvl')}")
        outline = ol is not None and ol.get(_w("val"), "9") != "9"
        out[sid] = (name_el.get(_w("val")) if name_el is not None else sid, outline)
    return out


def _has_text(root: etree._Element) -> bool:
    return any((t.text or "").strip() for t in root.iter(T))


def _side_parts(zf: zipfile.ZipFile, names: set[str], budget: _Budget, flags: Counter[str]) -> None:
    for name in sorted(names):
        if re.fullmatch(r"word/(header|footer)\d*\.xml", name):
            if _has_text(_parse(budget.read(zf, name))):
                flags["headers_footers"] += 1
        elif name in ("word/footnotes.xml", "word/endnotes.xml"):
            root = _parse(budget.read(zf, name))
            # Separator notes carry a w:type attribute; real notes do not.
            real = [n for n in root if n.get(_w("type")) is None and _has_text(n)]
            if real:
                flags["footnotes" if "foot" in name else "endnotes"] += len(real)
        elif name == "word/comments.xml":
            n = len(_parse(budget.read(zf, name)).findall(_w("comment")))
            if n:
                flags["comments"] += n
    rels = "word/_rels/document.xml.rels"
    if rels in names:
        for rel in _parse(budget.read(zf, rels)).iterchildren(f"{{{PKG_REL}}}Relationship"):
            if rel.get("TargetMode") == "External" and rel.get("Type") != HYPERLINK_REL:
                flags["external_relationships"] += 1


_WARNINGS = {
    "text_boxes": "Text inside text boxes or shapes was not extracted.",
    "tracked_changes": "The document has tracked changes. Insertions were kept and deletions were left out.",
    "footnotes": "Footnotes were not extracted.",
    "endnotes": "Endnotes were not extracted.",
    "comments": "Comments were not extracted.",
    "headers_footers": "Header and footer text was not extracted.",
    "embedded_content": "Embedded objects or imported content were not extracted.",
    "external_relationships": "The document links to external resources. They were ignored and never fetched.",
}


def extract_docx(path: Path, limits: Limits) -> Extraction:
    """Extract blocks from a DOCX that has already passed ``check_docx``."""
    budget = _Budget(limits.max_uncompressed)
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError):
        raise DocxRejected("upload.corrupt", "The file is not a readable .docx archive.") from None
    with zf:
        names = {i.filename for i in zf.infolist()}
        styles = _styles(zf, names, budget)
        root = _parse(budget.read(zf, "word/document.xml"))
        body = root.find(_w("body"))
        if body is None:
            raise DocxRejected("upload.corrupt", "The document has no body.")
        walker = _Walker(styles)
        walker.walk(body, None)
        _side_parts(zf, names, budget, walker.flags)

    warnings = [{"code": code, "message": msg, "count": walker.flags[code]}
                for code, msg in _WARNINGS.items() if walker.flags[code]]
    script_counts: Counter[str] = Counter(s for b in walker.blocks for s in b.scripts)
    stats = {
        "blocks": len(walker.blocks),
        "paragraphs": walker.paragraph_index,
        "empty_paragraphs": walker.empty_paragraphs,
        "tables": walker.tables,
        "characters": sum(b.char_count for b in walker.blocks),
        "kinds": dict(Counter(b.kind for b in walker.blocks)),
        "scripts": dict(script_counts),
        "provenance": "paragraph",  # DOCX has no fixed pages (FR-ING-7)
    }
    return Extraction(blocks=walker.blocks, warnings=warnings, stats=stats)
