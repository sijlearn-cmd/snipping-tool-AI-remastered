"""PDF export (reportlab). No GUI code here, so scripts and tests can use it directly."""

from __future__ import annotations

from xml.sax.saxutils import escape

from PIL import Image

from snapdoc.export.common import DEFAULT_TITLE, info_rows, step_heading
from snapdoc.model import ReportSettings, Step


# --------------------------------------------------------------------------
# PDF export
# --------------------------------------------------------------------------
def export_pdf(steps: list[Step], s: ReportSettings, out_path: str) -> str:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import Image as RLImage
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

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

    doc = SimpleDocTemplate(
        out_path,
        pagesize=letter,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=0.9 * inch,
        bottomMargin=0.9 * inch,
        title=s.title,
        author=s.tester,
    )
    avail_w = page_w - 2 * margin
    avail_h = page_h - 1.8 * inch - 1.1 * inch

    story = [Paragraph(escape(s.title or DEFAULT_TITLE), title_st)]
    rows = info_rows(s, steps)
    t = Table(
        [[Paragraph(f"<b>{escape(k)}</b>", body), Paragraph(escape(v), body)] for k, v in rows],
        colWidths=[1.6 * inch, avail_w - 1.6 * inch],
    )
    t.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9D3E3")),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2F8")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(t)
    if s.description:
        story += [Spacer(1, 14), Paragraph(escape(s.description).replace("\n", "<br/>"), body)]

    for i, step in enumerate(steps, 1):
        story.append(PageBreak())
        story.append(Paragraph(escape(step_heading(i, step)), h_st))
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
