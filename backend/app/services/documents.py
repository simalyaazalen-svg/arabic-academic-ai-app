from io import BytesIO
from typing import Tuple

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from weasyprint import HTML

from app.schemas import ProcessedDocument
from app.services.html_builder import build_document_html


TITLE_COLORS = {
    1: RGBColor(21, 62, 117),
    2: RGBColor(124, 45, 18),
    3: RGBColor(22, 101, 52),
}


def html_to_pdf_bytes(html: str) -> bytes:
    return HTML(string=html).write_pdf()


def _set_paragraph_rtl(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_pr = paragraph._p.get_or_add_pPr()
    bidi = p_pr.find(qn("w:bidi"))
    if bidi is None:
        bidi = OxmlElement("w:bidi")
        p_pr.append(bidi)
    bidi.set(qn("w:val"), "1")


def _set_run_rtl(run) -> None:
    run.font.name = "Noto Naskh Arabic"
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:ascii"), "Noto Naskh Arabic")
    r_fonts.set(qn("w:hAnsi"), "Noto Naskh Arabic")
    r_fonts.set(qn("w:cs"), "Noto Naskh Arabic")
    rtl = OxmlElement("w:rtl")
    rtl.set(qn("w:val"), "1")
    r_pr.append(rtl)


def _add_page_number(paragraph) -> None:
    _set_paragraph_rtl(paragraph)
    run = paragraph.add_run("صفحة ")
    _set_run_rtl(run)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def _add_rtl_paragraph(document: Document, text: str, *, bold: bool = False, size: int = 14, color: RGBColor | None = None):
    paragraph = document.add_paragraph()
    _set_paragraph_rtl(paragraph)
    run = paragraph.add_run(text)
    _set_run_rtl(run)
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return paragraph


def doc_to_docx_bytes(doc: ProcessedDocument) -> bytes:
    document = Document()

    normal_style = document.styles["Normal"]
    normal_style.font.name = "Noto Naskh Arabic"
    normal_style.font.size = Pt(14)
    normal_style._element.rPr.rFonts.set(qn("w:cs"), "Noto Naskh Arabic")

    section = document.sections[0]
    section.right_margin = Pt(56)
    section.left_margin = Pt(56)
    section.top_margin = Pt(72)
    section.bottom_margin = Pt(72)
    _add_page_number(section.footer.paragraphs[0])

    title = _add_rtl_paragraph(document, doc.title, bold=True, size=24, color=TITLE_COLORS[1])
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if doc.subtitle:
        subtitle = _add_rtl_paragraph(document, doc.subtitle, size=16, color=RGBColor(71, 85, 105))
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    document.add_page_break()

    _add_rtl_paragraph(document, "فهرس المحتويات", bold=True, size=20, color=TITLE_COLORS[1])
    for idx, section_obj in enumerate(doc.sections, start=1):
        prefix = "" if section_obj.level == 1 else "    " * (section_obj.level - 1)
        _add_rtl_paragraph(document, f"{prefix}{idx}. {section_obj.title}", size=13)

    if doc.abstract:
        document.add_page_break()
        _add_rtl_paragraph(document, "الملخص", bold=True, size=20, color=TITLE_COLORS[1])
        _add_rtl_paragraph(document, doc.abstract, size=14)
        if doc.keywords:
            _add_rtl_paragraph(document, "الكلمات المفتاحية: " + "، ".join(doc.keywords), bold=True, size=13)

    document.add_page_break()

    for idx, section_obj in enumerate(doc.sections, start=1):
        size = 20 if section_obj.level == 1 else 17 if section_obj.level == 2 else 15
        color = TITLE_COLORS.get(section_obj.level, TITLE_COLORS[1])
        _add_rtl_paragraph(document, section_obj.title, bold=True, size=size, color=color)
        for paragraph in section_obj.paragraphs:
            if paragraph.strip():
                _add_rtl_paragraph(document, paragraph.strip(), size=14)

    output = BytesIO()
    document.save(output)
    return output.getvalue()


def generate_outputs(doc: ProcessedDocument) -> Tuple[str, bytes, bytes]:
    html = build_document_html(doc)
    pdf = html_to_pdf_bytes(html)
    docx = doc_to_docx_bytes(doc)
    return html, pdf, docx
