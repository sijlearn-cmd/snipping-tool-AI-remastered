"""Pieces of the Word report: page header (logo, text, watermark) and the title block / cover page.

Kept apart from docx_export.py so that file stays small. No GUI code here.
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from snapdoc.export.common import DEFAULT_TITLE, info_rows, logo_size_in
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings, Step

_HEADER_DISTANCE_IN = 0.3  # page edge to header; Word's default (0.5) wastes room under a logo
_HEADER_PAD_IN = 0.1  # breathing room between the header and the body text
_MAX_LOGO_PX = 1200  # embed a smaller copy of a huge logo; 4000 px adds nothing at 0.5 in tall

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


def rgb(hex_color: str):
    from docx.shared import RGBColor

    return RGBColor.from_string(hex_color.lstrip("#").upper())


def _logo_picture(run, logo: Path, height_in: float, max_width_in: float) -> None:
    """Add the logo to `run` at `height_in` tall (shrunk to `max_width_in` wide if very wide)."""
    from docx.shared import Inches

    with Image.open(logo) as im:
        im.load()
        w_in, h_in = logo_size_in(im.size, height_in, max_width_in)
        if max(im.size) > _MAX_LOGO_PX:
            im.thumbnail((_MAX_LOGO_PX, _MAX_LOGO_PX))
        buf = io.BytesIO()
        im.save(buf, format="PNG")
    buf.seek(0)
    run.add_picture(buf, width=Inches(w_in), height=Inches(h_in))


def add_header(sec, s: ReportSettings, t: ReportTemplate, logo: Path | None, content_w: float) -> float:
    """Fill the page header; return the inches the header needs beyond the top margin (usually 0).

    With a cover page the first page gets an empty header and footer.
    """
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml import parse_xml
    from docx.shared import Inches, Pt

    text = s.header_text or s.title
    hp = sec.header.paragraphs[0]
    if logo:
        sec.header_distance = Inches(_HEADER_DISTANCE_IN)
        _logo_picture(hp.add_run(), logo, t.logo_height_in, content_w / 2)
        hp.paragraph_format.tab_stops.add_tab_stop(Inches(content_w), WD_TAB_ALIGNMENT.RIGHT)
        text_run = hp.add_run(f"\t{text}" if text else "")
        runs = [text_run]
    else:
        hp.text = text
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        runs = hp.runs
    for r in runs:
        r.font.size = Pt(9)
        r.font.color.rgb = rgb(t.muted)
    if s.watermark_on and s.watermark_text.strip():
        sec.header._element.append(
            parse_xml(_WATERMARK_XML.replace("{text}", _xml_escape(s.watermark_text.strip())))
        )
    if s.cover_page:
        sec.different_first_page_header_footer = True
        sec.first_page_header.is_linked_to_previous = False  # create the (empty) first-page parts
        sec.first_page_footer.is_linked_to_previous = False
    if not logo:
        return 0.0
    return max(0.0, _HEADER_DISTANCE_IN + t.logo_height_in + _HEADER_PAD_IN - t.margin_top_in)


def add_title_block(
    doc, s: ReportSettings, t: ReportTemplate, steps: list[Step], logo: Path | None, content_w: float
) -> None:
    """Title, summary table and description. On a cover page it also carries the big logo."""
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import parse_xml
    from docx.shared import Inches

    if s.cover_page and logo:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _logo_picture(p.add_run(), logo, t.cover_logo_height_in, content_w)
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


# --------------------------------------------------------------------------
# Table of contents: a real TOC field whose cached result is already filled in
# --------------------------------------------------------------------------
_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_FRONT_PAGES = 2  # summary/cover + contents page, before the first step (an estimate; Word refreshes it)
# Elements that must come after w:updateFields inside settings.xml (schema order).
_AFTER_UPDATE_FIELDS = ("hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids", "mathPr")


def toc_bookmark(number: int) -> str:
    return f"_Toc_step_{number}"


def bookmark_heading(heading, number: int) -> None:
    """Wrap a step heading's text in a bookmark so the contents list can link to it."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    start, end = OxmlElement("w:bookmarkStart"), OxmlElement("w:bookmarkEnd")
    for el in (start, end):
        el.set(qn("w:id"), str(number))
    start.set(qn("w:name"), toc_bookmark(number))
    p = heading._p
    first_run = p.find(qn("w:r"))
    if first_run is not None:
        first_run.addprevious(start)
    else:
        p.append(start)
    p.append(end)


def _fld(kind: str):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    r = OxmlElement("w:r")
    el = OxmlElement("w:fldChar")
    el.set(qn("w:fldCharType"), kind)
    r.append(el)
    return r


def _instr(text: str):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    r = OxmlElement("w:r")
    el = OxmlElement("w:instrText")
    el.set(qn("xml:space"), "preserve")
    el.text = f" {text} "
    r.append(el)
    return r


def _text_run(text: str, tab: bool = False):
    from docx.oxml import OxmlElement

    r = OxmlElement("w:r")
    if tab:
        r.append(OxmlElement("w:tab"))
    else:
        t = OxmlElement("w:t")
        t.text = text  # lxml escapes &, < and > when the file is written
        r.append(t)
    return r


def _toc_entry(doc, heading: str, number: int, page: int, content_w: float, first: bool, last: bool):
    """One pre-filled line: the heading as a link, a dotted tab and the page number (a PAGEREF field)."""
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches

    para = doc.add_paragraph()
    para.paragraph_format.tab_stops.add_tab_stop(
        Inches(content_w), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    p = para._p
    if first:  # the whole list is ONE field: it begins in the first line and ends in the last
        p.append(_fld("begin"))
        p.append(_instr('TOC \\o "1-1" \\h \\z \\u'))
        p.append(_fld("separate"))
    link = OxmlElement("w:hyperlink")
    link.set(qn("w:anchor"), toc_bookmark(number))
    link.set(qn("w:history"), "1")
    link.append(_text_run(heading))
    link.append(_text_run("", tab=True))
    for part in (_fld("begin"), _instr(f"PAGEREF {toc_bookmark(number)} \\h"), _fld("separate")):
        link.append(part)
    link.append(_text_run(str(page)))
    link.append(_fld("end"))
    p.append(link)
    if last:
        p.append(_fld("end"))


def add_contents(
    doc, s: ReportSettings, t: ReportTemplate, headings: list[str], pages: list[list[int]], content_w: float
) -> None:
    """A "Contents" page listing every step heading. Does nothing when there are no steps."""
    if not (s.table_of_contents and headings):
        return
    title = doc.add_heading("Contents", level=2)  # level 2: the \\o "1-1" field must not list itself
    title.paragraph_format.page_break_before = True
    title.runs[0].font.color.rgb = rgb(t.accent)
    page_of = {idx: _FRONT_PAGES + n + 1 for n, group in enumerate(pages) for idx in group}
    for i, heading in enumerate(headings):
        _toc_entry(doc, heading, i + 1, page_of[i], content_w, i == 0, i == len(headings) - 1)


def enable_update_fields(doc) -> None:
    """Ask Word to refresh fields (page numbers in the contents) when it opens the file."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    root = doc.settings.element
    if root.find(qn("w:updateFields")) is not None:
        return
    el = OxmlElement("w:updateFields")
    el.set(qn("w:val"), "true")
    for child in root:
        if child.tag in {qn(f"w:{name}") for name in _AFTER_UPDATE_FIELDS}:
            child.addprevious(el)
            return
    root.append(el)
