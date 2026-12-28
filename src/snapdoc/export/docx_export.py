"""Word (.docx) export. No GUI code here, so scripts and tests can use it directly."""

from __future__ import annotations

from PIL import Image

from snapdoc.export.common import (
    fit_step_image,
    logo_file,
    prepared_images,
    resolve_template,
    status_color,
    step_heading,
    step_notes,
    step_pages,
    step_status,
)
from snapdoc.export.docx_parts import (
    add_contents,
    add_header,
    add_title_block,
    bookmark_heading,
    enable_update_fields,
)
from snapdoc.export.docx_parts import rgb as _rgb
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


def export_docx(
    steps: list[Step], s: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write a Word report. Layout values come from the template (see export/templates.py)."""
    t = resolve_template(s, template)
    with prepared_images(steps, s.image_quality) as images:
        return _build(steps, images, s, t, out_path)


def _add_step(doc, number, step, image, t, s, image_box, new_page):
    """Heading, status, notes, timestamp and picture for one step."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt

    heading = doc.add_heading(step_heading(number, step), level=1)
    # "Page break before" on the heading, not an empty paragraph with a break: a full-page
    # screenshot can't push that empty paragraph onto a blank page of its own.
    heading.paragraph_format.page_break_before = new_page
    if s.table_of_contents:
        bookmark_heading(heading, number)
    if not new_page:
        heading.paragraph_format.space_before = Inches(t.pair_gap_in)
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
        w_in, h_in, _ = fit_step_image(step, im.size, image_box, t.max_upscale)
    doc.add_picture(image, width=Inches(w_in), height=Inches(h_in))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def _page_groups(steps, images, t, s, image_box) -> list[list[int]]:
    """`step_pages`, except that a pair is split when either step needs a page of its own."""
    groups = []
    for group in step_pages(len(steps), s.steps_per_page):
        own_page = []
        for i in group:
            with Image.open(images[i]) as im:
                own_page.append(fit_step_image(steps[i], im.size, image_box, t.max_upscale)[2])
        groups += [[i] for i in group] if any(own_page) else [group]
    return groups


def _build(steps: list[Step], images: list[str], s: ReportSettings, t: ReportTemplate, out_path: str) -> str:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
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

    logo = logo_file(s, t)
    extra = add_header(sec, s, t, logo, content_w)
    image_box = (image_box[0], image_box[1] - extra)  # a tall logo eats into the top margin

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

    # Title block (on its own first page when a cover page is asked for)
    add_title_block(doc, s, t, steps, logo, content_w)

    # Steps: one or two per page (steps_per_page)
    if s.steps_per_page == 2:  # each half page keeps its own 1.6 in for heading + timestamp
        half_h = (content_h - extra - 2 * 1.6 - t.pair_gap_in) / 2
        image_box = (image_box[0], half_h)
    pages = _page_groups(steps, images, t, s, image_box)
    add_contents(doc, s, t, [step_heading(i + 1, st) for i, st in enumerate(steps)], pages, content_w)
    if s.table_of_contents and steps:
        enable_update_fields(doc)

    # The first heading of each page breaks the page
    for page in pages:
        for pos, idx in enumerate(page):
            _add_step(doc, idx + 1, steps[idx], images[idx], t, s, image_box, new_page=pos == 0)

    doc.core_properties.title = s.title
    doc.core_properties.author = s.tester
    doc.save(out_path)
    return out_path
