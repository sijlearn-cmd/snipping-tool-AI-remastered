"""PDF export (reportlab). No GUI code here, so scripts and tests can use it directly."""

from __future__ import annotations

import hashlib
import io
import struct
from typing import Any
from xml.sax.saxutils import escape

from PIL import Image

from snapdoc.export.common import (
    DEFAULT_TITLE,
    fit_step_image,
    info_rows,
    logo_file,
    logo_size_in,
    prepared_images,
    resolve_template,
    status_color,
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


def _png_passthrough(path: str) -> tuple[bytes, int, int, int, int, bytes | None]:
    """(IDAT bytes, width, height, bit depth, colours per pixel, palette) of a PNG, ready to embed untouched.

    ReportLab would decode the PNG and re-compress raw pixels, losing PNG's row filters and its palette
    (the PDF came out ~1.7x the Word file). PDF's FlateDecode can read PNG rows directly (Predictor 15),
    so we copy the compressed data as is. Files that don't fit (alpha, interlaced, 16-bit) are first
    re-saved through Pillow as plain RGB.
    """
    with open(path, "rb") as f:
        raw = f.read()
    for attempt in range(2):
        pos, chunks, idat = 8, {}, []
        while pos < len(raw):
            size, kind = struct.unpack(">I4s", raw[pos : pos + 8])
            body = raw[pos + 8 : pos + 8 + size]
            if kind == b"IDAT":
                idat.append(body)
            else:
                chunks[kind] = body
            pos += 12 + size
        w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
        if ctype in (0, 2, 3) and interlace == 0 and depth <= 8 and b"tRNS" not in chunks:
            palette = chunks[b"PLTE"] if ctype == 3 else None
            return b"".join(idat), w, h, depth, {0: 1, 2: 3, 3: 1}[ctype], palette
        if attempt:
            break
        with Image.open(io.BytesIO(raw)) as im:
            rgba = im.convert("RGBA")
        flat = Image.new("RGB", rgba.size, "white")
        flat.paste(rgba, mask=rgba.getchannel("A"))
        buf = io.BytesIO()
        flat.save(buf, format="PNG", optimize=True)
        raw = buf.getvalue()
    raise ValueError(f"cannot embed {path}")


def _png_flowable(path: str, width: float, height: float):
    """An image flowable that copies the PNG's compressed data into the PDF as is (see `_png_passthrough`)."""
    from reportlab.pdfbase import pdfdoc
    from reportlab.platypus import Flowable

    data, px_w, px_h, depth, colours, palette = _png_passthrough(path)
    # Same picture twice -> stored once. The name covers everything that decides how it looks (palette
    # pixels are only colour numbers); the fixed-size header with the palette's length keeps fields apart.
    colour_table = palette or b""
    header = struct.pack(">IIBBI", px_w, px_h, depth, colours, len(colour_table))
    name = hashlib.sha1(header + colour_table + data).hexdigest()

    class _Hex(pdfdoc.PDFObject):
        def __init__(self, raw: bytes) -> None:
            self.raw = raw

        def format(self, document):
            return b"<" + self.raw.hex().encode() + b">"

    class _PngXObject(pdfdoc.PDFImageXObject):
        def __init__(self) -> None:
            super().__init__(name)
            self.width, self.height, self.streamContent = px_w, px_h, data  # type: ignore[assignment]

        def format(self, document):
            stream = pdfdoc.PDFStream(content=data)
            d = stream.dictionary
            d["Type"] = pdfdoc.PDFName("XObject")
            d["Subtype"] = pdfdoc.PDFName("Image")
            d["Width"], d["Height"], d["BitsPerComponent"] = px_w, px_h, depth
            if palette:
                d["ColorSpace"] = pdfdoc.PDFArray(
                    [
                        pdfdoc.PDFName("Indexed"),
                        pdfdoc.PDFName("DeviceRGB"),
                        len(palette) // 3 - 1,
                        _Hex(palette),
                    ]
                )
            else:
                d["ColorSpace"] = pdfdoc.PDFName("DeviceRGB" if colours == 3 else "DeviceGray")
            d["Filter"] = pdfdoc.PDFName("FlateDecode")
            d["DecodeParms"] = pdfdoc.PDFDictionary(
                {"Predictor": 15, "Colors": colours, "BitsPerComponent": depth, "Columns": px_w}
            )
            return stream.format(document)

    class _PngImage(Flowable):
        def __init__(self) -> None:
            super().__init__()
            self.width, self.height, self.hAlign = width, height, "CENTER"

        def wrap(self, availWidth, availHeight):
            return self.width, self.height

        def draw(self):
            c: Any = self.canv
            reg = c._doc.getXObjectName(name)
            if not c._doc.idToObject.get(reg):
                obj = _PngXObject()
                c._setXObjects(obj)
                c._doc.Reference(obj, reg)
                c._doc.addForm(name, obj)
            c._currentPageHasImages = 1
            c._formsinuse.append(name)  # lists the picture in this page's resources
            c.saveState()
            c.scale(self.width, self.height)
            c._code.append(f"/{reg} Do")
            c.restoreState()

    return _PngImage()


def _bold(font: str) -> str:
    return {"Times-Roman": "Times-Bold"}.get(font, f"{font}-Bold")  # reportlab's built-in font names


def _fit(text: str, font: str, size: float, width: float) -> str:
    """`text`, or as much of its start as fits in `width` points with "…" after it."""
    from reportlab.pdfbase.pdfmetrics import stringWidth

    if stringWidth(text, font, size) <= width:
        return text
    keep, too_long = 0, len(text)
    while too_long - keep > 1:  # binary search for the longest start that fits
        mid = (keep + too_long) // 2
        if stringWidth(text[:mid] + "…", font, size) <= width:
            keep = mid
        else:
            too_long = mid
    return text[:keep].rstrip() + "…"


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
            line_y = header_y - 0.07 * inch
            line_w = page_w - 2 * margin
            header_room = line_w
            if logo:
                height_in = min(t.logo_height_in, (page_h - line_y) / inch - 0.05)  # stay on the page
                # a long header leaves the logo its own width, up to a quarter of the line
                kept_w, _ = logo_size_in(logo_px, height_in, line_w / inch / 4)
                header_room -= (kept_w + 0.2) * inch
            header = _fit(s.header_text or s.title, t.font_pdf, 8.5, header_room)
            self.drawRightString(page_w - margin, header_y, header)
            self.setStrokeColor(colors.HexColor(t.table_border))
            self.line(margin, line_y, page_w - margin, line_y)
            if logo:
                text_w = self.stringWidth(header, t.font_pdf, 8.5)
                room_in = (line_w - text_w) / inch - 0.2  # never run into the header text
                lw, lh = logo_size_in(logo_px, height_in, max(room_in, 0.1))
                self.drawImage(
                    str(logo), margin, line_y + 0.04 * inch, lw * inch, lh * inch,
                    preserveAspectRatio=True, mask="auto",
                )  # fmt: skip
            footer, number, gap = s.footer_text, "", "    |    "
            footer_room = line_w
            if s.page_numbers:
                number = f"Page {self._pageNumber} of {total}"  # type: ignore[attr-defined]
                # measured with the widest number, so every page cuts the footer at the same place
                footer_room -= self.stringWidth(f"{gap}Page {total} of {total}", t.font_pdf, 8.5)
            footer = _fit(footer, t.font_pdf, 8.5, footer_room)
            self.drawCentredString(page_w / 2, margin_top * 0.55, gap.join(p for p in (footer, number) if p))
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
            typed = escape(text).replace("\n", "<br/>")  # keep the tester's line breaks, as Word does
            parts.append(Paragraph(f"<b>{escape(label)}:</b> {typed}", body))
        if s.show_timestamps and step.captured_at:
            parts.append(Paragraph(escape(f"Captured {step.captured_at}"), small))
        parts.append(Spacer(1, 8))
        with Image.open(images[i]) as im:
            w_in, h_in, _ = fit_step_image(step, im.size, (image_box[0], box_h), t.max_upscale)
        try:
            parts.append(_png_flowable(images[i], w_in * inch, h_in * inch))
        except (
            ValueError,
            KeyError,
            struct.error,
            OSError,
        ):  # not a PNG we can copy: let ReportLab decode it
            img = RLImage(images[i], width=w_in * inch, height=h_in * inch)
            img.hAlign = "CENTER"
            parts.append(img)
        # A heading is never split from its image, unless the step is taller than a whole page.
        return KeepTogether(parts)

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
