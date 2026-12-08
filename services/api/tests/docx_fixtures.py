"""Reproducible, self-authored DOCX fixtures (TEST_AND_EVALUATION_PLAN §2).

Every fixture is generated in memory, so no binary files live in the repo and
all text is original and rights-clean.
"""

from __future__ import annotations

import io
import zipfile

import docx

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
DOC_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
MACRO_CT = "application/vnd.ms-word.document.macroEnabled.main+xml"

TELUGU = "రాము వర్షంలో స్టేషన్‌కి పరుగెత్తాడు."
HINDI = "सीता ने खिड़की से बाहर देखा।"
MIXED = "Ramu: ఇది చాలా late అయింది, let's go!"


def python_docx_story() -> bytes:
    """A Word-style story built with python-docx: headings, lists, a table, three scripts."""
    d = docx.Document()
    d.add_heading("The Last Train", level=1)
    d.add_paragraph("Rain hammered the platform as Ramu ran for the last train.")
    d.add_paragraph("")  # empty paragraph: counted, not emitted
    d.add_paragraph("Grab the umbrella", style="List Bullet")
    d.add_paragraph("Find the ticket", style="List Number")
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text = "Character"
    t.cell(0, 1).text = "Note"
    t.cell(1, 0).text = "Ramu"
    t.cell(1, 1).text = TELUGU
    d.add_heading("Chapter Two", level=2)
    d.add_paragraph(HINDI)
    d.add_paragraph(MIXED)
    d.add_paragraph("Cafe\u0301 au lait")  # decomposed é, normalized to NFC on extraction
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def raw_docx(body: str, *, extra_parts: dict[str, bytes | str] | None = None,
             doc_rels: str = "", content_type: str = DOC_CT, extra_ns: str = "") -> bytes:
    """A minimal hand-written package, for structures python-docx cannot produce."""
    ct = ('<?xml version="1.0" encoding="UTF-8"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          f'<Override PartName="/word/document.xml" ContentType="{content_type}"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
            'relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    document = (f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{W_NS}" {extra_ns}>'
                f'<w:body>{body}</w:body></w:document>')
    parts: dict[str, bytes | str] = {"[Content_Types].xml": ct, "_rels/.rels": rels, "word/document.xml": document}
    if doc_rels:
        parts["word/_rels/document.xml.rels"] = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{doc_rels}'
            '</Relationships>')
    parts.update(extra_parts or {})
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in parts.items():
            zf.writestr(name, data)
    return buf.getvalue()


def p(text: str, style: str | None = None) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'


def simple_docx(*paragraphs: str) -> bytes:
    return raw_docx("".join(p(t) for t in paragraphs))


def empty_docx() -> bytes:
    return raw_docx("<w:p/><w:p><w:r><w:t>   </w:t></w:r></w:p>")


def tricky_docx() -> bytes:
    """Text boxes, tracked changes, footnotes, comments, headers, external refs, AlternateContent."""
    mc = 'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
    body = (
        p("Opening line.")
        + '<w:p><w:r><w:t>Kept </w:t></w:r><w:ins w:id="1" w:author="a"><w:r><w:t>inserted </w:t></w:r></w:ins>'
          '<w:del w:id="2" w:author="a"><w:r><w:delText>deleted </w:delText></w:r></w:del>'
          '<w:r><w:t>text.</w:t></w:r></w:p>'
        + '<w:p><w:r><w:t>Before box.</w:t></w:r><w:r><mc:AlternateContent><mc:Choice Requires="wps">'
          '<w:drawing><w:txbxContent><w:p><w:r><w:t>Secret box text</w:t></w:r></w:p></w:txbxContent>'
          '</w:drawing></mc:Choice><mc:Fallback><w:pict><w:txbxContent><w:p><w:r><w:t>Secret box text</w:t>'
          '</w:r></w:p></w:txbxContent></w:pict></mc:Fallback></mc:AlternateContent></w:r></w:p>'
        + '<w:sdt><w:sdtContent>' + p("Inside a content control.") + '</w:sdtContent></w:sdt>'
        + '<w:p><w:r><w:t>Tab</w:t><w:tab/><w:t>and</w:t><w:br/><w:t>break</w:t></w:r></w:p>'
    )
    notes = (f'<w:footnotes xmlns:w="{W_NS}"><w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:t> </w:t>'
             '</w:r></w:p></w:footnote><w:footnote w:id="1"><w:p><w:r><w:t>A real footnote.</w:t></w:r></w:p>'
             '</w:footnote></w:footnotes>')
    comments = f'<w:comments xmlns:w="{W_NS}"><w:comment w:id="0"><w:p/></w:comment></w:comments>'
    header = f'<w:hdr xmlns:w="{W_NS}"><w:p><w:r><w:t>DRAFT</w:t></w:r></w:p></w:hdr>'
    rels = ('<Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
            'image" Target="http://attacker.invalid/x.png" TargetMode="External"/>'
            '<Relationship Id="rId8" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
            'hyperlink" Target="https://example.com" TargetMode="External"/>')
    return raw_docx(body, extra_ns=mc, doc_rels=rels, extra_parts={
        "word/footnotes.xml": notes, "word/comments.xml": comments, "word/header1.xml": header})


def nested_table_docx() -> bytes:
    inner = '<w:tbl><w:tr><w:tc>' + p("inner") + '</w:tc></w:tr></w:tbl>'
    body = (p("before")
            + '<w:tbl><w:tr><w:tc>' + p("a1") + '</w:tc><w:tc>' + p("b1") + inner + '</w:tc></w:tr>'
            '<w:tr><w:tc>' + p("a2") + '</w:tc><w:tc>' + p("b2") + '</w:tc></w:tr></w:tbl>'
            + p("after"))
    return raw_docx(body)


# -- malicious and malformed ---------------------------------------------

def docm_renamed() -> bytes:
    return raw_docx(p("macro doc"), content_type=MACRO_CT, extra_parts={"word/vbaProject.bin": b"\x00" * 64})


def vba_part_only() -> bytes:
    return raw_docx(p("sneaky"), extra_parts={"word/vbaProject.bin": b"\x00" * 64})


def encrypted_ooxml() -> bytes:
    # The shape of an encrypted OOXML file: an OLE container with an EncryptionInfo stream.
    return (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 504 + "EncryptionInfo".encode("utf-16-le")
            + b"\x00" * 1024)


def legacy_doc() -> bytes:
    return b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 2048


def truncated() -> bytes:
    data = python_docx_story()
    return data[: len(data) // 2]


def pdf_renamed() -> bytes:
    return b"%PDF-1.7\n1 0 obj << /Type /Catalog >> endobj\n%%EOF\n"


def zip_bomb(size: int = 8 * 1024 * 1024) -> bytes:
    return raw_docx(p("bomb"), extra_parts={"word/media/pad.bin": b"\x00" * size})


def zip_without_docx_parts() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("hello.txt", "not a document")
    return buf.getvalue()


def broken_xml() -> bytes:
    return raw_docx("<w:p><w:r><w:t>unclosed")


def xxe_docx() -> bytes:
    """An external-entity payload. The parser must neither resolve nor fetch it."""
    buf = io.BytesIO()
    doc = ('<?xml version="1.0"?><!DOCTYPE d [<!ENTITY x SYSTEM "file:///C:/Windows/win.ini">]>'
           f'<w:document xmlns:w="{W_NS}"><w:body><w:p><w:r><w:t>A&x;B</w:t></w:r></w:p></w:body></w:document>')
    src = zipfile.ZipFile(io.BytesIO(simple_docx("x")))
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for info in src.infolist():
            zf.writestr(info.filename, doc if info.filename == "word/document.xml" else src.read(info.filename))
    return buf.getvalue()


# -- PDF and TXT (D-018) ---------------------------------------------------

def _pdf(pages: list[list[str]]) -> bytes:
    """A minimal, valid PDF. Each page is a list of text lines (ASCII), drawn top-down."""
    objs: list[bytes] = []
    n_pages = len(pages)
    font_id = 3 + 2 * n_pages
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(n_pages))
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode())
    for i, lines in enumerate(pages):
        ops = ["BT /F1 12 Tf 14 TL 72 720 Td"]
        for ln in lines:
            esc = ln.replace("\\", "\\\\").replace("(", "\(").replace(")", "\)")
            ops.append(f"({esc}) Tj T*")
        ops.append("ET")
        stream = "\n".join(ops).encode() if lines else b""
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {4 + 2 * i} 0 R "
                    f"/Resources << /Font << /F1 {font_id} 0 R >> >> >>".encode())
        objs.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


PDF_PAGE_1 = [
    "The Last Train",
    "",
    "Rain hammered the platform as Ramu ran for the last train, his",
    "ticket soaked through and his heart louder than the engine.",
    "",
    "He did not look back.",
]
PDF_PAGE_2 = ["Chapter Two", "", "Sita waited at the far end of the line."]


def text_pdf() -> bytes:
    return _pdf([PDF_PAGE_1, PDF_PAGE_2])


def pdf_with_blank_page() -> bytes:
    return _pdf([PDF_PAGE_1, [], PDF_PAGE_2])


def image_only_pdf() -> bytes:
    return _pdf([[], []])


def encrypted_pdf() -> bytes:
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter(clone_from=PdfReader(io.BytesIO(text_pdf())))
    w.encrypt(user_password="secret-user", owner_password="secret-owner", algorithm="AES-128")
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def owner_only_protected_pdf() -> bytes:
    """Opens without a password (common for "protected" PDFs); it must be accepted."""
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter(clone_from=PdfReader(io.BytesIO(text_pdf())))
    w.encrypt(user_password="", owner_password="owner-only", algorithm="AES-128")
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def truncated_pdf() -> bytes:
    data = text_pdf()
    return data[:60]


STORY_TXT = (
    "The Last Train\n\n"
    "Rain hammered the platform as Ramu ran for the last train.\n"
    "His ticket was soaked through.\n\n\n"
    f"{TELUGU}\n\n"
    f"{HINDI}\n\n"
    "Cafe\u0301 au lait\n"
)


def story_txt(encoding: str = "utf-8") -> bytes:
    if encoding == "utf-8-sig":
        return STORY_TXT.encode("utf-8-sig")
    if encoding == "utf-16":
        return STORY_TXT.encode("utf-16")  # with BOM
    return STORY_TXT.encode("utf-8")


def latin1_txt() -> bytes:
    return "Caf\xe9 cr\xe8me".encode("latin-1")  # not valid UTF-8: must be rejected, not guessed


def binary_blob() -> bytes:
    return bytes(range(256)) * 4


def rtf_file() -> bytes:
    return b"{\rtf1\ansi Hello}"
