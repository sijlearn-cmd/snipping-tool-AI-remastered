"""Editing tools in the preview: drag with Highlight/Box -> annotation stored on the step."""

from __future__ import annotations

import json

import pytest
from PIL import Image
from PySide6.QtCore import QPoint, QSettings, Qt

from snapdoc import capture, session
from snapdoc.gui import main_window as mw
from snapdoc.gui.colour_bar import ColourBar
from snapdoc.gui.tools import LineTool, PenTool, Style, default_tools, snap_45
from snapdoc.imaging import Arrow, Box, Ellipse, Line
from snapdoc.imaging.annotations import Marker


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.resize(1200, 800)
    w.show()
    w.add_image(Image.new("RGB", (800, 600), "white"), caption="page")
    return w


def _drag(qtbot, widget, a: QPoint, b: QPoint):
    qtbot.mousePress(widget, Qt.LeftButton, pos=a)
    qtbot.mouseMove(widget, b)
    qtbot.mouseRelease(widget, Qt.LeftButton, pos=b)


def test_rect_tool_makes_annotation_in_image_pixels():
    box = next(t for t in default_tools() if t.id == "box")
    box.press(10, 20)
    box.move(110, 70)
    assert box.release(110, 70) == Box(10, 20, 100, 50)


def test_tiny_drag_makes_nothing():
    box = default_tools()[1]
    box.press(5, 5)
    assert box.release(6, 6) is None


@pytest.mark.parametrize(
    "tool_id, cls",
    [("highlight", Marker), ("box", Box), ("ellipse", Ellipse), ("line", Line), ("arrow", Arrow)],
)
def test_drawing_on_preview_saves_annotation(qtbot, window, tool_id, cls):
    window.editor.tool_buttons[tool_id].setChecked(True)
    preview = window.editor.preview
    r = preview.image_rect()
    _drag(qtbot, preview, r.topLeft() + QPoint(10, 10), r.center())
    step = window.doc.steps[0]
    assert len(step.annotations) == 1 and isinstance(step.annotations[0], cls)
    a = step.annotations[0]
    if isinstance(a, Marker):
        x, span = a.points[0][0], a.points[-1][0] - a.points[0][0]
    else:
        x, span = (a.x1, a.x2 - a.x1) if isinstance(a, Line | Arrow) else (a.x, a.w)
    assert 0 <= x < 400 and span > 50  # converted to screenshot pixels (image is 800 px wide)
    data = json.loads((window.doc.folder / session.SESSION_FILE).read_text())
    assert data["steps"][0]["annotations"][0]["kind"] == a.kind
    assert "✎1" in window.steps_panel.list.item(0).text()


def test_only_one_tool_active(window):
    b = window.editor.tool_buttons
    b["highlight"].setChecked(True)
    b["box"].setChecked(True)
    assert not b["highlight"].isChecked()
    assert window.editor.active_tool().id == "box"
    b["box"].setChecked(False)
    assert window.editor.active_tool() is None


def test_clear_marks(window):
    window.doc.add_annotation(window.doc.steps[0].id, Box(1, 1, 10, 10))
    window.editor.refresh()
    window.editor.clear_btn.trigger()
    assert window.doc.steps[0].annotations == []


def test_no_annotation_without_a_tool(qtbot, window):
    preview = window.editor.preview
    _drag(qtbot, preview, QPoint(100, 100), QPoint(300, 300))
    assert window.doc.steps[0].annotations == []


def test_drawing_at_200_percent_lands_in_screenshot_pixels(qtbot, window):
    preview = window.editor.preview
    preview.vp.zoom_at(2.0 / preview.zoom(), (0, 0))  # 200 %, top-left of the image at the view's top-left
    preview.vp.offset = (0.0, 0.0)
    window.editor.tool_buttons["box"].setChecked(True)
    _drag(qtbot, preview, QPoint(100, 60), QPoint(300, 260))
    assert window.doc.steps[0].annotations == [Box(50, 30, 100, 100)]
    assert window.editor.zoom_label.text() == "200 %"


def test_zoom_buttons_and_new_step_resets_to_fit(window):
    ed = window.editor
    fit = ed.preview.zoom()
    ed.zoom_buttons["in"].click()
    assert ed.preview.zoom() > fit
    ed.zoom_buttons["actual"].click()
    assert ed.preview.zoom() == 1.0
    window.add_image(Image.new("RGB", (400, 300), "white"), caption="two")
    assert ed.preview.vp.fitted
    ed.zoom_buttons["fit"].click()
    assert ed.preview.vp.fitted


def test_left_drag_without_tool_pans(qtbot, window):
    preview = window.editor.preview
    preview.vp.zoom_at(3.0, (0, 0))  # zoom in so the image is bigger than the view
    before = preview.vp.offset
    _drag(qtbot, preview, QPoint(300, 300), QPoint(250, 280))
    assert preview.vp.offset == (before[0] - 50, before[1] - 20)
    assert window.doc.steps[0].annotations == []


def _line_tool(tool_id="arrow") -> LineTool:
    tool = next(t for t in default_tools() if t.id == tool_id)
    assert isinstance(tool, LineTool)
    return tool


def test_line_tool_ignores_tiny_drags():
    tool = _line_tool()
    tool.press(50, 50)
    assert tool.release(52, 51) is None


def test_arrow_tool_ends_where_drag_ended():
    tool = _line_tool()
    tool.press(10, 20)
    tool.move(60, 40)
    assert tool.release(110, 70) == Arrow(10, 20, 110, 70)


@pytest.mark.parametrize(
    "end, snapped", [((100, 3), (100, 0)), ((4, -100), (0, -100)), ((70, 75), (72.5, 72.5))]
)
def test_shift_snaps_to_45_degrees(end, snapped):
    x, y = snap_45(0, 0, *end)
    assert abs(x - snapped[0]) < 1 and abs(y - snapped[1]) < 1
    tool = _line_tool("line")
    tool.press(0, 0)
    ann = tool.release(*end, snap=True)
    assert isinstance(ann, Line) and (ann.x2, ann.y2) == (round(x), round(y))


def test_shift_drag_on_preview_snaps(qtbot, window):
    window.editor.tool_buttons["line"].setChecked(True)
    preview = window.editor.preview
    a = preview.image_rect().center()
    qtbot.mousePress(preview, Qt.LeftButton, pos=a)
    qtbot.mouseRelease(preview, Qt.LeftButton, Qt.ShiftModifier, pos=a + QPoint(120, 6))
    line = window.doc.steps[0].annotations[0]
    assert line.y1 == line.y2 and line.x2 > line.x1


def test_tool_with_blue_style_makes_blue_box():
    style = Style(color="#1e88e5", width=9)
    box = next(t for t in default_tools(style) if t.id == "box")
    box.press(0, 0)
    assert box.release(50, 40) == Box(0, 0, 50, 40, color="#1e88e5", width=9)


def test_tools_share_one_style_and_highlight_uses_highlight_colour():
    tools = default_tools()
    tools[0].style.highlight_color = "#76ff03"
    hl, line = tools[0], next(t for t in tools if t.id == "line")
    hl.press(0, 0)
    ann = hl.release(30, 30)
    assert isinstance(ann, Marker) and ann.color == "#76ff03"
    line.style.color = "#000000"
    line.press(0, 0)
    assert line.release(40, 0) == Line(0, 0, 40, 0, color="#000000")


def test_colour_bar_one_click_and_recent_colours_survive_restart(qtbot, tmp_path):
    qs = QSettings(str(tmp_path / "c.ini"), QSettings.IniFormat)
    style = Style()
    bar = ColourBar(style, qs)
    qtbot.addWidget(bar)
    qtbot.mouseClick(bar.colour_buttons["#1e88e5"], Qt.LeftButton)
    qtbot.mouseClick(bar.highlight_buttons["#ff4081"], Qt.LeftButton)
    bar.width_spin.setValue(12)
    assert (style.color, style.highlight_color, style.width) == ("#1e88e5", "#ff4081", 12)
    assert bar.colour_buttons["#1e88e5"].isChecked() and bar.highlight_buttons["#ff4081"].isChecked()
    bar.set_colour("#43A047")
    qs.sync()
    bar2 = ColourBar(Style(), QSettings(str(tmp_path / "c.ini"), QSettings.IniFormat))
    qtbot.addWidget(bar2)
    assert bar2.recent.to_list() == ["#43a047", "#1e88e5"]
    shown = [b for b in bar2.recent_buttons if not b.isHidden()]
    assert len(shown) == 2
    qtbot.mouseClick(shown[1], Qt.LeftButton)  # one click on a recent colour reuses it
    assert bar2.recent.to_list() == ["#1e88e5", "#43a047"]


def test_colour_bar_more_uses_colour_dialog(qtbot, tmp_path, monkeypatch):
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QColorDialog

    monkeypatch.setattr(QColorDialog, "getColor", lambda *a, **k: QColor("#123456"))
    style = Style()
    bar = ColourBar(style, QSettings(str(tmp_path / "c.ini"), QSettings.IniFormat))
    qtbot.addWidget(bar)
    bar.more_btn.click()
    assert style.color == "#123456" and bar.recent.to_list() == ["#123456"]


def test_step_editor_box_uses_chosen_colour(window):
    ed = window.editor
    ed.colour_bar.qs = window.qs  # keep the test out of the real settings
    ed.colour_bar.set_colour("#8e24aa")
    ed.colour_bar.width_spin.setValue(7)
    box = next(t for t in ed.tools if t.id == "box")
    box.press(10, 10)
    assert box.release(60, 60) == Box(10, 10, 50, 50, color="#8e24aa", width=7)


def test_crop_tool_stores_an_operation_and_reset_removes_it(qtbot, window):
    window.editor.tool_buttons["crop"].setChecked(True)
    preview = window.editor.preview
    r = preview.image_rect()
    _drag(qtbot, preview, r.topLeft() + QPoint(10, 10), r.center())
    step = window.doc.steps[0]
    assert step.annotations == []  # a crop is an operation, not a mark
    assert [type(op).__name__ for op in step.operations] == ["Crop"]
    assert window.editor.reset_crop_btn.isEnabled()
    window.editor.reset_crop_btn.trigger()
    assert step.operations == []
    assert not window.editor.reset_crop_btn.isEnabled()


def test_badge_tool_one_click_numbers_1_2_3(qtbot, window):
    ed = window.editor
    ed.tool_buttons["badge"].setChecked(True)
    preview = ed.preview
    r = preview.image_rect()
    for dx in (20, 60, 100):
        qtbot.mouseClick(preview, Qt.LeftButton, pos=r.topLeft() + QPoint(dx, 30))
    assert [a.number for a in window.doc.steps[0].annotations] == [1, 2, 3]


def test_text_tool_enter_commits_esc_cancels_empty_makes_nothing(qtbot, window):
    ed = window.editor
    ed.tool_buttons["text"].setChecked(True)
    preview = ed.preview
    pos = preview.image_rect().topLeft() + QPoint(40, 40)
    qtbot.mouseClick(preview, Qt.LeftButton, pos=pos)
    assert ed.text_popup.isVisible()
    qtbot.keyClicks(ed.text_popup, "Step one")
    qtbot.keyClick(ed.text_popup, Qt.Key_Return)
    [t] = window.doc.steps[0].annotations
    assert t.text == "Step one" and not ed.text_popup.isVisible()
    qtbot.mouseClick(preview, Qt.LeftButton, pos=pos)  # Esc cancels
    qtbot.keyClicks(ed.text_popup, "nope")
    qtbot.keyClick(ed.text_popup, Qt.Key_Escape)
    qtbot.mouseClick(preview, Qt.LeftButton, pos=pos)  # empty text creates nothing
    qtbot.keyClick(ed.text_popup, Qt.Key_Return)
    assert len(window.doc.steps[0].annotations) == 1


# ---------- highlighter pen (card 101) ----------
def _pen(style: Style | None = None) -> PenTool:
    pen = next(t for t in default_tools(style) if t.id == "highlight")
    assert isinstance(pen, PenTool)
    return pen


def test_pen_collects_points_and_returns_marker():
    pen = _pen()
    pen.press(10, 10)
    for x, y in [(11, 10), (30, 25), (50, 10), (70, 25)]:  # (11, 10) is under 2 px from the start: skipped
        pen.move(x, y)
    assert pen.current_path()[:2] == [(10, 10), (30, 25)]
    assert pen.current_rect() is not None
    ann = pen.release(90, 10)
    assert isinstance(ann, Marker) and ann.points[0] == (10, 10) and ann.points[-1] == (90, 10)
    assert pen.current_path() == [] and pen.current_rect() is None


def test_pen_shift_straight():
    pen = _pen()
    pen.press(10, 10, straight=True)
    pen.move(60, 14, snap=True)
    ann = pen.release(100, 20, snap=True)  # nearly horizontal: snaps to 0 degrees
    assert isinstance(ann, Marker)
    assert ann.points[0] == (10, 10) and len(ann.points) == 2
    assert ann.points[1][1] == 10 and ann.points[1][0] > 90


def test_pen_click_is_dot():
    pen = _pen()
    pen.press(40, 50)
    ann = pen.release(40, 50)
    assert isinstance(ann, Marker) and ann.points == [(40, 50)]  # one point = a round dot when drawn


def test_pen_clamps_to_image(qtbot, window):
    window.editor.tool_buttons["highlight"].setChecked(True)
    preview = window.editor.preview
    r = preview.image_rect()
    qtbot.mousePress(preview, Qt.LeftButton, pos=r.center())
    qtbot.mouseMove(preview, r.bottomRight() + QPoint(300, 300))  # far outside the widget's image
    qtbot.mouseRelease(preview, Qt.LeftButton, pos=r.bottomRight() + QPoint(300, 300))
    (m,) = window.doc.steps[0].annotations
    assert isinstance(m, Marker)
    assert all(0 <= x <= 800 and 0 <= y <= 600 for x, y in m.points)
    assert m.points[-1] == (800, 600)


def test_pen_uses_style():
    st = Style(highlight_color="#76ff03", width=4)
    pen = _pen(st)
    pen.press(0, 0)
    ann = pen.release(40, 0)
    assert isinstance(ann, Marker) and ann.color == "#76ff03" and ann.width == 18  # Medium
    st.width, st.highlight_color = 6, "#ff4081"
    pen.press(0, 0)
    ann = pen.release(40, 0)
    assert isinstance(ann, Marker) and ann.color == "#ff4081" and ann.width == 27 and ann.width > 18
