"""Word (.docx) export. No GUI code here, so scripts and tests can use it directly."""

from __future__ import annotations

from PIL import Image

from snapdoc.export.common import (
    DEFAULT_TITLE,
    fit_image,
    info_rows,
    prepared_images,
    resolve_template,
    status_color,
    status_lines_height_in,
    step_heading,
    step_notes,
    step_status,
)
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings, Step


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
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _rgb(hex_color: str):
    from docx.shared import RGBColor

    return RGBColor.from_string(hex_color.lstrip("#").upper())


def export_docx(
    steps: list[Step], s: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write a Word report. Layout values come from the template (see export/templates.py)."""
    t = resolve_template(s, template)
    with prepared_images(steps) as images:
        return _build(steps, images, s, t, out_path)


def _build(steps: list[Step], images: list[str], s: ReportSettings, t: ReportTemplate, out_path: str) -> str:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import parse_xml
    from docx.shared import Inches, Pt

    doc = Document()
    sec = doc.sections[0]
    page_w, page_h = t.page_size_in()
    sec.orientation = WD_ORIENT.LANDSCAPE if t.orientation == "landscape" else WD_ORIENT.PORTRAIT
    sec.page_width, sec.page_height = Inches(page_w), Inches(page_h)
    sec.left_margin = sec.right_margin = Inches(t.margin_side_in)
    sec.top_margin = sec.bottom_margin = Inches(t.margin_top_in)
    content_w, content_h = t.content_size_in()
    image_box = (content_w, content_h - 1.6)  # leave room for the heading and timestamp (less -> blank pages)

    normal = doc.styles["Normal"]
    normal.font.name = t.font_docx
    normal.font.size = Pt(11)
    for style in ("Title", "Heading 1"):
        doc.styles[style].font.color.rgb = _rgb(t.accent)

    # Header
    hp = sec.header.paragraphs[0]
    hp.text = s.header_text or s.title
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in hp.runs:
        r.font.size = Pt(9)
        r.font.color.rgb = _rgb(t.muted)
    if s.watermark_on and s.watermark_text.strip():
        sec.header._element.append(
            parse_xml(_WATERMARK_XML.replace("{text}", _xml_escape(s.watermark_text.strip())))
        )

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
        r.font.color.rgb = _rgb(t.muted)

    # Title block
    doc.add_heading(s.title or DEFAULT_TITLE, level=0)
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for k, v in info_rows(s, steps):
        cells = table.add_row().cells
        cells[0].text, cells[1].text = k, v
        cells[0].paragraphs[0].runs[0].bold = True
        cells[0].width, cells[1].width = Inches(1.6), Inches(content_w - 1.6)
        shd = parse_xml(
            '<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            f'w:val="clear" w:color="auto" w:fill="{t.table_fill.lstrip("#")}"/>'
        )
        cells[0]._tc.get_or_add_tcPr().append(shd)
    table.columns[0].width, table.columns[1].width = Inches(1.6), Inches(content_w - 1.6)
    if s.description:
        doc.add_paragraph()
        doc.add_paragraph(s.description)

    # Steps: one per page so screenshots stay big and readable
    for i, (step, image) in enumerate(zip(steps, images, strict=True), 1):
        heading = doc.add_heading(step_heading(i, step), level=1)
        # "Page break before" on the heading, not an empty paragraph with a break: a full-page
        # screenshot can't push that empty paragraph onto a blank page of its own.
        heading.paragraph_format.page_break_before = True
        status = step_status(step)
        if status:
            run = doc.add_paragraph().add_run(status.upper())
            run.bold = True
            run.font.color.rgb = _rgb(status_color(t, status))
        for label, text in step_notes(step):
            p = doc.add_paragraph()
            p.add_run(f"{label}: ").bold = True
            p.add_run(text)
        if s.show_timestamps and step.captured_at:
            p = doc.add_paragraph(f"Captured {step.captured_at}")
            p.runs[0].font.size = Pt(9)
            p.runs[0].font.color.rgb = _rgb(t.muted)
        with Image.open(image) as im:
            box = (image_box[0], image_box[1] - status_lines_height_in(step))
            w_in, h_in = fit_image(im.size, box, t.max_upscale)
        doc.add_picture(image, width=Inches(w_in), height=Inches(h_in))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.core_properties.title = s.title
    doc.core_properties.author = s.tester
    doc.save(out_path)
    return out_path
