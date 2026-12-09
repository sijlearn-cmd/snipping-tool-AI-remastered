"""page_sketch: boxes for the Export dialog's small picture of the page (card 80). No Qt."""

from __future__ import annotations

from snapdoc.export import templates
from snapdoc.export.page_sketch import sketch
from snapdoc.model import ReportSettings


def _kinds(boxes):
    return [b.kind for b in boxes]


def test_two_per_page_slots():
    t = templates.BUILTIN["a4"]
    boxes = sketch(t, ReportSettings(steps_per_page=2))
    slots = [b for b in boxes if b.kind == "screenshot"]
    assert len(slots) == 2
    top, bottom = sorted(slots, key=lambda b: b.y)
    assert top.y + top.h <= bottom.y  # one above the other, not overlapping
    w, h = t.page_size_in()
    left, right = t.margin_side_in / w, 1 - t.margin_side_in / w
    for b in slots:
        assert left <= b.x and b.x + b.w <= right + 1e-9
        assert t.margin_top_in / h <= b.y and b.y + b.h <= 1 - t.margin_top_in / h + 1e-9
    assert "header" in _kinds(boxes) and "footer" in _kinds(boxes)
    assert len([b for b in boxes if b.kind == "caption"]) == 2


def test_one_per_page_has_one_slot():
    boxes = sketch(templates.STANDARD, ReportSettings(steps_per_page=1))
    assert _kinds(boxes).count("screenshot") == 1


def test_watermark_and_cover():
    t = templates.STANDARD
    assert "watermark" not in _kinds(sketch(t, ReportSettings(watermark_on=False)))
    assert "watermark" in _kinds(sketch(t, ReportSettings(watermark_on=True)))
    cover = sketch(t, ReportSettings(cover_page=True), first_page=True)
    assert "cover_title" in _kinds(cover) and "screenshot" not in _kinds(cover)
    later = sketch(t, ReportSettings(cover_page=True), first_page=False)
    assert "cover_title" not in _kinds(later) and "screenshot" in _kinds(later)


def test_landscape_ratio():
    land = templates.BUILTIN["landscape"]
    w, h = land.page_size_in()
    assert w > h
    boxes = sketch(land, ReportSettings())
    assert all(0 <= b.x <= 1 and 0 <= b.y <= 1 and b.x + b.w <= 1.0001 and b.y + b.h <= 1.0001 for b in boxes)
    slot = next(b for b in boxes if b.kind == "screenshot")
    assert slot.w * w > slot.h * h  # a wide page gives a wide slot
