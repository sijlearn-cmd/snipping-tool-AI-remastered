"""PDF contents page and bookmarks (reportlab). Kept apart so pdf_export.py stays small."""

from __future__ import annotations

from typing import Any
from xml.sax.saxutils import escape

STEP_STYLE = "H"  # paragraph style name of step headings; the doc class looks for it


def contents_doc_class() -> type:
    """A SimpleDocTemplate that reports each step heading to the contents and the PDF outline."""
    from reportlab.platypus import Paragraph, SimpleDocTemplate

    class ContentsDoc(SimpleDocTemplate):
        def afterFlowable(self, flowable: Any) -> None:  # reportlab hook, called after each flowable
            if isinstance(flowable, Paragraph) and flowable.style.name == STEP_STYLE:
                text = flowable.getPlainText()
                marks = self.canv.__dict__.setdefault("_step_marks", [])
                key = f"step-{len(marks) + 1}"  # the canvas is new on every pass, so keys repeat
                # The two-pass canvas writes pages late, so the bookmark is made on replay
                # (see write_step_marks), when the page reference is the right one.
                marks.append((self.page, key, text))
                # The contents Paragraph reads markup, so escape "<" and "&" in captions.
                self.notify("TOCEntry", (0, escape(text), self.page, key))

    return ContentsDoc


def write_step_marks(canv: Any) -> None:
    """Add the PDF bookmarks recorded for the page the canvas is about to write."""
    for page, key, text in getattr(canv, "_step_marks", []):
        if page == canv._pageNumber:
            canv.bookmarkPage(key)
            canv.addOutlineEntry(text, key, 0, 0)


def contents_flowables(font: str, accent: str, muted: str) -> list[Any]:
    """Page break, the 'Contents' heading and the contents table."""
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import PageBreak, Paragraph, Spacer, TableStyle
    from reportlab.platypus.tableofcontents import TableOfContents

    head = ParagraphStyle("ContentsHead", fontName=font, fontSize=18, textColor=colors.HexColor(accent))
    entry = ParagraphStyle("ContentsEntry", fontSize=10.5, leading=14, textColor=colors.HexColor(muted))
    toc = TableOfContents()
    toc.levelStyles = [entry]
    toc.tableStyle = TableStyle([("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)])
    toc.dotsMinLevel = 0  # dotted leader between the heading and its page number
    toc.rightColumnWidth = 0.5 * inch
    return [PageBreak(), Paragraph("Contents", head), Spacer(1, 10), toc]
