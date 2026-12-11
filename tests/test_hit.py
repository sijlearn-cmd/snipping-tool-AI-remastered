"""Hit-testing, bounds and moving marks (no Qt), plus the Select tool in the preview."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QPoint, Qt

from snapdoc.gui.preview import Preview
from snapdoc.gui.tools import SelectTool, default_tools
from snapdoc.imaging import Arrow, Box, Ellipse, Highlight, Line
from snapdoc.imaging.annotations import Badge, ClickMarker, Marker, Redact, Text
from snapdoc.imaging.hit import bounds, hit_test, moved

# (mark, a point on/in it, a point well outside it)
CASES = [
    (Box(100, 100, 100, 60, width=4), (100, 130), (150, 130)),  # edge hit; centre of a box misses
    (Highlight(100, 100, 100, 60), (150, 130), (50, 50)),  # filled: inside hits
    (Ellipse(100, 100, 100, 60, width=4), (100, 130), (150, 130)),
    (Line(10, 10, 110, 10, width=4), (60, 10), (60, 60)),
    (Arrow(10, 10, 110, 10, width=4), (60, 11), (60, 60)),
    (ClickMarker(50, 50, radius=18), (50, 50), (150, 150)),
    (Badge(50, 50, 1, size=28), (55, 50), (150, 150)),
    (Text(100, 100, "Hello"), (105, 108), (300, 300)),
    (Redact(100, 100, 100, 60), (150, 130), (50, 50)),
]


@pytest.mark.parametrize("mark, inside, outside", CASES)
def test_hit_inside_and_outside(mark, inside, outside):
    assert hit_test([mark], *inside) == 0
    assert hit_test([mark], *outside) is None


def test_outline_marks_do_not_hit_their_empty_middle():
    assert hit_test([Box(100, 100, 100, 60)], 150, 130) is None
    assert hit_test([Ellipse(100, 100, 100, 60)], 150, 130) is None


def test_edge_tolerance():
    box = Box(100, 100, 100, 60, width=4)
    assert hit_test([box], 100 - 5, 130) == 0
    assert hit_test([box], 100 - 20, 130) is None


def test_top_most_wins():
    marks = [Highlight(0, 0, 100, 100), Highlight(50, 50, 100, 100)]
    assert hit_test(marks, 75, 75) == 1
    assert hit_test(marks, 10, 10) == 0


def test_moved_returns_a_shifted_copy():
    box = Box(1, 2, 3, 4)
    assert moved(box, 10, -1) == Box(11, 1, 3, 4)
    assert box == Box(1, 2, 3, 4)
    assert moved(Arrow(0, 0, 5, 5), 2, 3) == Arrow(2, 3, 7, 8)
    assert moved(ClickMarker(5, 5), 1, 1) == ClickMarker(6, 6)
    assert moved(Badge(5, 5, 2), 1, 1) == Badge(6, 6, 2)
    assert moved(Text(5, 5, "hi"), 1, 2) == Text(6, 7, "hi")
    assert moved(Redact(5, 5, 9, 9), 1, 1) == Redact(6, 6, 9, 9)


def test_bounds():
    assert bounds(Box(1, 2, 3, 4)) == (1, 2, 3, 4)
    assert bounds(Line(10, 20, 4, 8)) == (4, 8, 6, 12)
    assert bounds(Redact(1, 2, 3, 4)) == (1, 2, 3, 4)
    assert bounds(Badge(50, 50, 1, size=28)) == (36, 36, 28, 28)
    x, y, w, h = bounds(Text(10, 20, "Hello"))
    assert (x, y) == (10, 20) and w > 10 and h > 10


def _preview(qtbot, marks):
    from PIL import Image

    from snapdoc.gui.step_editor import pil_to_pixmap

    p = Preview()
    qtbot.addWidget(p)
    p.resize(800, 600)
    p.show()
    p.set_pixmap(pil_to_pixmap(Image.new("RGB", (400, 300), "white")))
    p.actual_size()
    tool = next(t for t in default_tools() if t.id == "select")
    assert isinstance(tool, SelectTool)
    p.set_tool(tool)
    p.set_marks(marks)
    return p, tool


def _widget_pt(p, x, y):
    vx, vy = p.vp.image_to_view(x, y)
    return QPoint(round(vx), round(vy))


def test_select_drag_emits_move(qtbot):
    p, tool = _preview(qtbot, [Highlight(50, 50, 100, 60)])
    moves = []
    p.annotationMoved.connect(lambda i, dx, dy: moves.append((i, dx, dy)))
    a, b = _widget_pt(p, 80, 80), _widget_pt(p, 120, 95)
    qtbot.mousePress(p, Qt.LeftButton, pos=a)
    qtbot.mouseMove(p, b)
    qtbot.mouseRelease(p, Qt.LeftButton, pos=b)
    assert tool.selected == 0
    assert moves == [(0, 40, 15)]


def test_select_click_selects_and_empty_click_deselects(qtbot):
    p, tool = _preview(qtbot, [Highlight(50, 50, 100, 60)])
    qtbot.mouseClick(p, Qt.LeftButton, pos=_widget_pt(p, 80, 80))
    assert tool.selected == 0
    qtbot.mouseClick(p, Qt.LeftButton, pos=_widget_pt(p, 300, 250))
    assert tool.selected is None


def test_delete_and_escape(qtbot):
    p, tool = _preview(qtbot, [Highlight(50, 50, 100, 60)])
    deleted = []
    p.annotationDeleted.connect(deleted.append)
    qtbot.mouseClick(p, Qt.LeftButton, pos=_widget_pt(p, 80, 80))
    qtbot.keyClick(p, Qt.Key_Escape)
    assert tool.selected is None
    qtbot.keyClick(p, Qt.Key_Delete)
    assert deleted == []  # nothing selected -> nothing deleted
    qtbot.mouseClick(p, Qt.LeftButton, pos=_widget_pt(p, 80, 80))
    qtbot.keyClick(p, Qt.Key_Backspace)
    assert deleted == [0]


def test_marker_hit_and_bounds():
    m = Marker(points=[(10, 10), (110, 10), (110, 60)], width=18)
    assert hit_test([m], 60, 12) == 0
    assert hit_test([m], 110, 40) == 0
    assert hit_test([m], 60, 50) is None  # 40 px from the stroke
    assert bounds(m) == (1, 1, 118, 68)  # points' box grown by width / 2


def test_marker_moved():
    m = Marker(points=[(10, 10), (20, 30)])
    assert moved(m, 5, -2).points == [(15, 8), (25, 28)]
    assert m.points == [(10, 10), (20, 30)]
