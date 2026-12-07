"""PDF export (reportlab). No GUI code here, so scripts and tests can use it directly."""

from __future__ import annotations

from xml.sax.saxutils import escape

from PIL import Image

from snapdoc.export.common import (
    DEFAULT_TITLE,
    fit_image,
    info_rows,
    logo_file,
    logo_size_in,
    prepared_images,
    resolve_template,
    status_color,
    status_lines_height_in,
    step_heading,
    step_notes,
    step_pages,
    step_status,
)
from snapdoc.export.pdf_parts import STEP_STYLE, contents_doc_class, contents_flowables, write_step_marks
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings, Step


def export_pdf(
    steps: list[Step], s: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write a PDF report. Layout values come from the template (see export/templates.py)."""
    t = resolve_template(s, template)
    with prepared_images(steps, s.image_quality) as images:
        return _build(steps, images, s, t, out_path)


def _bold(font: str) -> str:
    return {"Times-Roman": "Times-Bold"}.get(font, f"{font}-Bold")  # reportlab's built-in font names


def _build(steps: list[Step], images: list[str], s: ReportSettings, t: ReportTemplate, out_path: str) -> str:
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (
        Flowable,
        KeepTogether,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
    from reportlab.platypus import Image as RLImage

    page_w, page_h = (v * inch for v in t.page_size_in())
    margin = t.margin_side_in * inch
    margin_top = t.margin_top_in * inch
    logo = logo_file(s, t)
    logo_px: tuple[int, int] = (0, 0)
    if logo:
        with Image.open(logo) as lim:
            logo_px = lim.size

    class NumberedCanvas(rl_canvas.Canvas):
        """Two-pass canvas so we can print 'Page X of Y'."""

        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()  # type: ignore[attr-defined]  # reportlab internal, standard "Page X of Y" recipe

        def save(self):
            total = len(self._saved)
            for state in self._saved:
                self.__dict__.update(state)
                self._decorate(total)
                super().showPage()
            super().save()

        def _decorate(self, total):
            write_step_marks(self)
            on_cover = s.cover_page and self._pageNumber == 1  # type: ignore[attr-defined]
            # Translucent watermark (drawn over the page, so keep it light)
            if s.watermark_on and s.watermark_text.strip():
                self.saveState()
                self.setFillColor(colors.Color(0.6, 0.6, 0.6, alpha=0.28))
                self.setFont(_bold(t.font_pdf), 80)
                self.translate(page_w / 2, page_h / 2)
                self.rotate(45)
                self.drawCentredString(0, -28, s.watermark_text.strip())
                self.restoreState()
            if on_cover:
                return  # the cover has no header, footer or page number
            self.saveState()
            self.setFont(t.font_pdf, 8.5)
            self.setFillColor(colors.HexColor(t.muted))
            header_y = page_h - margin_top * 0.6
            header = s.header_text or s.title
            self.drawRightString(page_w - margin, header_y, header)
            line_y = header_y - 0.07 * inch
            self.setStrokeColor(colors.HexColor(t.table_border))
            self.line(margin, line_y, page_w - margin, line_y)
            if logo:
                text_w = self.stringWidth(header, t.font_pdf, 8.5)
                room_in = (page_w - 2 * margin - text_w) / inch - 0.2  # never run into the header text
                height_in = min(t.logo_height_in, (page_h - line_y) / inch - 0.05)  # stay on the page
                lw, lh = logo_size_in(logo_px, height_in, max(room_in, 0.1))
                self.drawImage(
                    str(logo), margin, line_y + 0.04 * inch, lw * inch, lh * inch,
                    preserveAspectRatio=True, mask="auto",
                )  # fmt: skip
            parts = []
            if s.footer_text:
                parts.append(s.footer_text)
            if s.page_numbers:
                parts.append(f"Page {self._pageNumber} of {total}")  # type: ignore[attr-defined]
            self.drawCentredString(page_w / 2, margin_top * 0.55, "    |    ".join(parts))
            self.restoreState()

    styles = getSampleStyleSheet()
    accent = colors.HexColor(t.accent)
    bold = _bold(t.font_pdf)
    title_st = ParagraphStyle(
        "T", parent=styles["Title"], alignment=0, fontSize=24, spaceAfter=14, fontName=bold, textColor=accent
    )
    h_st = ParagraphStyle(
        STEP_STYLE, parent=styles["Heading2"], fontSize=14, spaceAfter=4, fontName=bold, textColor=accent
    )
    small = ParagraphStyle("S", parent=styles["Normal"], fontSize=8.5, textColor=colors.HexColor(t.muted))
    body = ParagraphStyle("B", parent=styles["Normal"], fontName=t.font_pdf)

    toc_on = s.table_of_contents and bool(steps)
    doc = (contents_doc_class() if toc_on else SimpleDocTemplate)(
        out_path,
        pagesize=(page_w, page_h),
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin_top,
        bottomMargin=margin_top,
        title=s.title,
        author=s.tester,
    )
    avail_w = page_w - 2 * margin
    content_w_in, content_h_in = t.content_size_in()
    image_box = (content_w_in, content_h_in - 1.1)  # leave room for the step heading and timestamp

    story: list[Flowable] = []
    if logo and s.cover_page:
        lw, lh = logo_size_in(logo_px, t.cover_logo_height_in, avail_w / inch)
        cover_logo = RLImage(str(logo), width=lw * inch, height=lh * inch)
        cover_logo.hAlign = "LEFT"
        story += [cover_logo, Spacer(1, 18)]
    story.append(Paragraph(escape(s.title or DEFAULT_TITLE), title_st))
    rows = info_rows(s, steps)
    info_table = Table(
        [[Paragraph(f"<b>{escape(k)}</b>", body), Paragraph(escape(v), body)] for k, v in rows],
        colWidths=[1.6 * inch, avail_w - 1.6 * inch],
    )
    info_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(t.table_border)),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor(t.table_fill)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(info_table)
    if s.description:
        story += [Spacer(1, 14), Paragraph(escape(s.description).replace("\n", "<br/>"), body)]

    if toc_on:
        story += contents_flowables(bold, t.accent, t.muted)

    per_page = 2 if s.steps_per_page == 2 else 1
    # Two per page: each step gets half the height (minus the gap); one per page: the whole page.
    box_h = (image_box[1] - 1.1 - t.pair_gap_in) / 2 if per_page == 2 else image_box[1]

    def step_block(i: int) -> Flowable:
        step = steps[i]
        parts: list[Flowable] = [Paragraph(escape(step_heading(i + 1, step)), h_st)]
        status = step_status(step)
        if status:
            color = status_color(t, status)
            parts.append(Paragraph(f'<font color="{color}"><b>{status.upper()}</b></font>', body))
        for label, text in step_notes(step):
            parts.append(Paragraph(f"<b>{escape(label)}:</b> {escape(text)}", body))
        if s.show_timestamps and step.captured_at:
            parts.append(Paragraph(escape(f"Captured {step.captured_at}"), small))
        parts.append(Spacer(1, 8))
        with Image.open(images[i]) as im:
            w_in, h_in = fit_image(
                im.size, (image_box[0], box_h - status_lines_height_in(step)), t.max_upscale
            )
        img = RLImage(images[i], width=w_in * inch, height=h_in * inch)  # full-res pixels embedded
        img.hAlign = "CENTER"
        parts.append(img)
        return KeepTogether(parts)  # a heading is never split from its image

    for group in step_pages(len(steps), per_page):
        story.append(PageBreak())
        for n, i in enumerate(group):
            if n:
                story.append(Spacer(1, t.pair_gap_in * inch))
            story.append(step_block(i))

    if toc_on:
        doc.multiBuild(story, canvasmaker=NumberedCanvas)  # extra passes fill in the real page numbers
    else:
        doc.build(story, canvasmaker=NumberedCanvas)
    return out_path
