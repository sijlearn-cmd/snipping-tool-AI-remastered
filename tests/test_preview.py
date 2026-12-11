"""Preview canvas: colours come from the current theme tokens at paint time (card 48)."""

from __future__ import annotations

import pytest
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap

from snapdoc.gui import theme
from snapdoc.gui.preview import Preview
from snapdoc.gui.tools import PenTool, RectTool, SelectTool, Style
from snapdoc.imaging.annotations import Box, Marker


@pytest.fixture(params=["light", "dark"])
def themed(request, qapp):
    theme.apply_theme(qapp, request.param)
    yield request.param
    theme.apply_theme(qapp, "light")


def _preview(qtbot, with_image: bool = True) -> Preview:
    w = Preview()
    qtbot.addWidget(w)
    w.resize(400, 300)
    if with_image:
        pm = QPixmap(200, 150)
        pm.fill(QColor(255, 0, 255))  # magenta: not a theme colour
        w.set_pixmap(pm, reset=True)
    w.show()
    return w


def _render(w: Preview) -> QImage:
    return w.grab().toImage()


def _has(img: QImage, hex_colour: str) -> bool:
    want = QColor(hex_colour).rgb()
    return any(img.pixel(x, y) == want for y in range(img.height()) for x in range(img.width()))


def test_canvas_colour_follows_theme(qtbot, themed):
    img = _render(_preview(qtbot))
    assert QColor(img.pixel(1, 1)).name() == theme.current_tokens()["canvas"]


def test_screenshot_outline_uses_border(qtbot, themed):
    w = _preview(qtbot)
    r = w.image_rect()
    img = _render(w)
    assert QColor(img.pixel(r.left(), r.top() + 10)).name() == theme.current_tokens()["border"]


def test_selection_outline_uses_accent(qtbot, themed):
    w = _preview(qtbot)
    tool = SelectTool()
    w.set_tool(tool)
    w.set_marks([Box(20, 20, 60, 40)])
    tool.selected = 0
    assert _has(_render(w), theme.current_tokens()["accent"])


def test_drag_outline_uses_accent(qtbot, themed):
    w = _preview(qtbot)
    tool = RectTool("box", "Box", "tip", make=lambda r, s: Box(r.x, r.y, r.w, r.h), style=Style())
    w.set_tool(tool)
    tool.press(10, 10)
    tool.move(80, 60)
    assert _has(_render(w), theme.current_tokens()["accent"])


def test_empty_state_uses_muted_and_subtitle_size(qtbot, themed, monkeypatch):
    sizes: list[int] = []
    orig = QPainter.setFont

    def spy(self, font):
        sizes.append(font.pixelSize())
        return orig(self, font)

    monkeypatch.setattr(QPainter, "setFont", spy)
    w = _preview(qtbot, with_image=False)
    img = _render(w)
    assert _has(img, theme.current_tokens()["muted"])
    assert theme.TYPE_SCALE["subtitle"][0] in sizes
    assert theme.TYPE_SCALE["body"][0] in sizes


def test_repaint_after_theme_switch(qtbot, qapp):
    theme.apply_theme(qapp, "light")
    try:
        w = _preview(qtbot)
        assert QColor(_render(w).pixel(1, 1)).name() == "#ebebeb"
        theme.apply_theme(qapp, "dark")
        assert QColor(_render(w).pixel(1, 1)).name() == "#141414"
    finally:
        theme.apply_theme(qapp, "light")


def test_no_hex_literals_left():
    import re
    from pathlib import Path

    src = Path(theme.__file__).parent
    for name in ("preview.py", "region_selector.py"):
        assert not re.search(r"#[0-9a-fA-F]{6}\b", (src / name).read_text()), name


def test_live_stroke_painted(qtbot, themed):
    w = _preview(qtbot)
    pen = PenTool("highlight", "Highlight", "tip", style=Style())
    w.set_tool(pen)
    before = _render(w)
    pen.press(20, 60)
    for x, y in [(60, 40), (100, 80), (140, 50)]:
        pen.move(x, y)
    w.update()
    after = _render(w)
    r = w.image_rect()
    px = after.pixel(r.left() + 60, r.top() + 40)  # on the stroke; the image is magenta under it
    assert px != before.pixel(r.left() + 60, r.top() + 40)


def test_marker_select_move_undo(tmp_path):
    from PIL import Image

    from snapdoc.document import Document
    from snapdoc.imaging.hit import hit_test

    doc = Document(tmp_path)
    step = doc.add_image(Image.new("RGB", (200, 100), "white"))
    doc.add_annotation(step.id, Marker([(10, 10), (60, 10)], width=18))
    assert hit_test(step.annotations, 30, 10) == 0  # Select can pick it
    doc.move_annotation(step.id, 0, 5, 7)
    assert step.annotations[0].points[0] == (15, 17)
    assert doc.restyle_annotation(step.id, 0, color="#76ff03", width=28)
    assert (step.annotations[0].color, step.annotations[0].width) == ("#76ff03", 28)
    doc.remove_annotation(step.id, 0)
    assert step.annotations == []
    for _ in range(4):  # remove, restyle, move, add
        assert doc.undo(step.id)
    assert step.annotations == []
    assert not doc.undo(step.id)
