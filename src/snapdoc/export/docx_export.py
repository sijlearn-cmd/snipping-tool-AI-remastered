"""Report export: turns captured steps into a Word (.docx) or PDF document.

No GUI code here, so this module can be reused from scripts -- for example,
to build a report from Playwright screenshots after an automated test run.
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List

from PIL import Image


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------
@dataclass
class Step:
    image_path: str
    caption: str = ""
    captured_at: str = field(default_factory=lambda: _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


@dataclass
class ReportSettings:
    title: str = "Test Evidence Report"
    tester: str = ""
    environment: str = ""
    description: str = ""
    header_text: str = ""
    footer_text: str = ""
    watermark_on: bool = False
    watermark_text: str = "DRAFT"
    show_timestamps: bool = True
    page_numbers: bool = True

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        known = {k: v for k, v in (d or {}).items() if k in cls.__dataclass_fields__}
        return cls(**known)


def _info_rows(s: ReportSettings):
    rows = [("Date", _dt.date.today().strftime("%B %d, %Y"))]
    if s.tester:
        rows.append(("Tester", s.tester))
    if s.environment:
        rows.append(("Environment", s.environment))
    return rows


# --------------------------------------------------------------------------
# Word export
# --------------------------------------------------------------------------
def _add_page_number_field(paragraph):
    """Append 'Page X of Y' using real Word fields so numbers stay correct."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    def field_run(instr):
        run = paragraph.add_run()
        for kind, text in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
            if kind:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), kind)
            elif text == instr:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = f" {instr} "
            else:
                el = OxmlElement("w:t")
                el.text = text
            run._r.append(el)
        return run

    paragraph.add_run("Page ")
    field_run("PAGE")
    paragraph.add_run(" of ")
    field_run("NUMPAGES")


_WATERMARK_XML = """
<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
     xmlns:v="urn:schemas-microsoft-com:vml"
     xmlns:o="urn:schemas-microsoft-com:office:office">
  <w:pPr><w:pStyle w:val="Header"/></w:pPr>
  <w:r>
    <w:pict>
      <v:shapetype id="_x0000_t136" coordsize="21600,21600" o:spt="136" adj="10800"
                   path="m@7,l@8,m@5,21600l@6,21600e">
        <v:formulas>
          <v:f eqn="sum #0 0 10800"/><v:f eqn="prod #0 2 1"/><v:f eqn="sum 21600 0 @1"/>
          <v:f eqn="sum 0 0 @2"/><v:f eqn="sum 21600 0 @3"/><v:f eqn="if @0 @3 0"/>
          <v:f eqn="if @0 21600 @1"/><v:f eqn="if @0 0 @2"/><v:f eqn="if @0 @4 21600"/>
          <v:f eqn="mid @5 @6"/><v:f eqn="mid @8 @5"/><v:f eqn="mid @7 @8"/>
          <v:f eqn="mid @6 @7"/><v:f eqn="sum @6 0 @5"/>
        </v:formulas>
        <v:path textpathok="t" o:connecttype="custom"
                o:connectlocs="@9,0;@10,10800;@11,21600;@12,10800"
                o:connectangles="270,180,90,0"/>
        <v:textpath on="t" fitshape="t"/>
        <o:lock v:ext="edit" text="t" shapetype="t"/>
      </v:shapetype>
      <v:shape id="PowerPlusWaterMarkObject1" o:spid="_x0000_s2049" type="#_x0000_t136"
               style="position:absolute;margin-left:0;margin-top:0;width:468pt;height:117pt;rotation:315;z-index:-251654144;mso-position-horizontal:center;mso-position-horizontal-relative:margin;mso-position-vertical:center;mso-position-vertical-relative:margin"
               o:allowincell="f" fillcolor="#c0c0c0" stroked="f">
        <v:fill opacity=".4"/>
        <v:textpath style="font-family:&quot;Calibri&quot;;font-size:1pt" string="{text}"/>
      </v:shape>
    </w:pict>
  </w:r>
</w:p>
"""


def _xml_escape(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace('"', "&quot;"))


def export_docx(steps: List[Step], s: ReportSettings, out_path: str) -> str:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import parse_xml
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Inches(1))
    sec.top_margin = sec.bottom_margin = Inches(0.9)
    usable_w = sec.page_width - sec.left_margin - sec.right_margin
    usable_h_in = 11 - 1.8 - 1.6  # page minus margins minus heading/caption room

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    # Header
    hp = sec.header.paragraphs[0]
    hp.text = s.header_text or s.title
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in hp.runs:
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    if s.watermark_on and s.watermark_text.strip():
        sec.header._element.append(parse_xml(
            _WATERMARK_XML.replace("{text}", _xml_escape(s.watermark_text.strip()))))

    # Footer
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if s.footer_text:
        fp.add_run(s.footer_text)
        if s.page_numbers:
            fp.add_run("    |    ")
    if s.page_numbers:
        _add_page_number_field(fp)
    for r in fp.runs:
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Title block
    doc.add_heading(s.title or "Test Evidence Report", level=0)
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for k, v in _info_rows(s) + [("Steps", str(len(steps)))]:
        cells = table.add_row().cells
        cells[0].text, cells[1].text = k, v
        cells[0].paragraphs[0].runs[0].bold = True
        cells[0].width, cells[1].width = Inches(1.6), Inches(4.9)
        shd = parse_xml('<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
                        'w:val="clear" w:color="auto" w:fill="EEF2F8"/>')
        cells[0]._tc.get_or_add_tcPr().append(shd)
    table.columns[0].width, table.columns[1].width = Inches(1.6), Inches(4.9)
    if s.description:
        doc.add_paragraph()
        doc.add_paragraph(s.description)

    # Steps: one per page so screenshots stay big and readable
    for i, step in enumerate(steps, 1):
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        doc.add_heading(f"Step {i}" + (f": {step.caption}" if step.caption else ""), level=1)
        if s.show_timestamps and step.captured_at:
            p = doc.add_paragraph(f"Captured {step.captured_at}")
            p.runs[0].font.size = Pt(9)
            p.runs[0].font.color.rgb = RGBColor(0x88, 0x88, 0x88)
        with Image.open(step.image_path) as im:
            w, h = im.size
        width_in = usable_w / 914400
        if h / w * width_in > usable_h_in:  # very tall shot: fit by height
            doc.add_picture(step.image_path, height=Inches(usable_h_in))
        else:
            doc.add_picture(step.image_path, width=usable_w)
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.core_properties.title = s.title
    doc.core_properties.author = s.tester
    doc.save(out_path)
    return out_path


# --------------------------------------------------------------------------
# PDF export
# --------------------------------------------------------------------------
def export_pdf(steps: List[Step], s: ReportSettings, out_path: str) -> str:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (Image as RLImage, PageBreak, Paragraph,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)
    from xml.sax.saxutils import escape

    page_w, page_h = letter
    margin = 1 * inch

    class NumberedCanvas(rl_canvas.Canvas):
        """Two-pass canvas so we can print 'Page X of Y'."""
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            for state in self._saved:
                self.__dict__.update(state)
                self._decorate(total)
                super().showPage()
            super().save()

        def _decorate(self, total):
            # Translucent watermark (drawn over the page, so keep it light)
            if s.watermark_on and s.watermark_text.strip():
                self.saveState()
                self.setFillColor(colors.Color(0.6, 0.6, 0.6, alpha=0.28))
                self.setFont("Helvetica-Bold", 80)
                self.translate(page_w / 2, page_h / 2)
                self.rotate(45)
                self.drawCentredString(0, -28, s.watermark_text.strip())
                self.restoreState()
            self.saveState()
            self.setFont("Helvetica", 8.5)
            self.setFillColor(colors.HexColor("#666666"))
            self.drawRightString(page_w - margin, page_h - 0.55 * inch, s.header_text or s.title)
            self.setStrokeColor(colors.HexColor("#DDDDDD"))
            self.line(margin, page_h - 0.62 * inch, page_w - margin, page_h - 0.62 * inch)
            parts = []
            if s.footer_text:
                parts.append(s.footer_text)
            if s.page_numbers:
                parts.append(f"Page {self._pageNumber} of {total}")
            self.drawCentredString(page_w / 2, 0.5 * inch, "    |    ".join(parts))
            self.restoreState()

    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("T", parent=styles["Title"], alignment=0, fontSize=24, spaceAfter=14)
    h_st = ParagraphStyle("H", parent=styles["Heading2"], fontSize=14, spaceAfter=4)
    small = ParagraphStyle("S", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor("#888888"))
    body = styles["Normal"]

    doc = SimpleDocTemplate(out_path, pagesize=letter, leftMargin=margin, rightMargin=margin,
                            topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                            title=s.title, author=s.tester)
    avail_w = page_w - 2 * margin
    avail_h = page_h - 1.8 * inch - 1.1 * inch

    story = [Paragraph(escape(s.title or "Test Evidence Report"), title_st)]
    rows = _info_rows(s) + [("Steps", str(len(steps)))]
    t = Table([[Paragraph(f"<b>{escape(k)}</b>", body), Paragraph(escape(v), body)] for k, v in rows],
              colWidths=[1.6 * inch, avail_w - 1.6 * inch])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9D3E3")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2F8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    if s.description:
        story += [Spacer(1, 14), Paragraph(escape(s.description).replace("\n", "<br/>"), body)]

    for i, step in enumerate(steps, 1):
        story.append(PageBreak())
        story.append(Paragraph(escape(f"Step {i}" + (f": {step.caption}" if step.caption else "")), h_st))
        if s.show_timestamps and step.captured_at:
            story.append(Paragraph(escape(f"Captured {step.captured_at}"), small))
        story.append(Spacer(1, 8))
        with Image.open(step.image_path) as im:
            w, h = im.size
        scale = min(avail_w / w, avail_h / h)
        img = RLImage(step.image_path, width=w * scale, height=h * scale)  # full-res pixels embedded
        img.hAlign = "CENTER"
        story.append(img)

    doc.build(story, canvasmaker=NumberedCanvas)
    return out_path
