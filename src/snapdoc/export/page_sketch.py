"""The Export dialog's little page picture, as data: boxes in page fractions (0-1). No Qt.

`sketch(template, settings)` says where the header, footer, cover title, screenshot slots, captions
and watermark band sit on one page. The GUI only paints these boxes.
"""

from __future__ import annotations

from dataclasses import dataclass

from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings

CAPTION_IN = 0.35  # our choice: room for one caption line under each screenshot
BAND_IN = 0.3  # header and footer band height


@dataclass(frozen=True)
class Box:
    kind: str  # header, footer, cover_title, screenshot, caption, watermark
    x: float
    y: float
    w: float
    h: float


def sketch(template: ReportTemplate, settings: ReportSettings, first_page: bool = True) -> list[Box]:
    """Boxes for one page: the cover on page one when it is on, else 1 or 2 screenshot slots."""
    pw, ph = template.page_size_in()
    mx, my = template.margin_side_in / pw, template.margin_top_in / ph
    cw, ch = 1 - 2 * mx, 1 - 2 * my
    band = min(BAND_IN, template.margin_top_in * 0.6) / ph
    gap_y = (template.margin_top_in - band * ph) / 2 / ph
    boxes = [
        Box("header", mx, gap_y, cw, band),
        Box("footer", mx, 1 - gap_y - band, cw, band),
    ]
    if first_page and settings.cover_page:
        boxes.append(Box("cover_title", mx + cw * 0.1, my + ch * 0.3, cw * 0.8, ch * 0.12))
    else:
        n = 2 if settings.steps_per_page == 2 else 1
        gap = template.pair_gap_in / ph if n == 2 else 0.0
        slot_h = (ch - gap * (n - 1)) / n
        cap = CAPTION_IN / ph
        for i in range(n):
            y = my + i * (slot_h + gap)
            boxes.append(Box("screenshot", mx, y, cw, slot_h - cap))
            boxes.append(Box("caption", mx, y + slot_h - cap, cw, cap * 0.7))
    if settings.watermark_on:
        boxes.append(Box("watermark", 0.15, 0.44, 0.7, 0.12))
    return boxes
