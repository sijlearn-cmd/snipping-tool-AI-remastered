"""Editing tools in the preview: drag with Highlight/Box -> annotation stored on the step."""

from __future__ import annotations

import json

import pytest
from PIL import Image
from PySide6.QtCore import QPoint, QSettings, Qt

from snapdoc import capture, session
from snapdoc.gui import main_window as mw
from snapdoc.gui.tools import default_tools
from snapdoc.imaging import Box, Highlight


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
    hl = default_tools()[0]
    hl.press(10, 20)
    hl.move(110, 70)
    ann = hl.release(110, 70)
    assert ann == Highlight(10, 20, 100, 50)


def test_tiny_drag_makes_nothing():
    box = default_tools()[1]
    box.press(5, 5)
    assert box.release(6, 6) is None


@pytest.mark.parametrize("tool_id, cls", [("highlight", Highlight), ("box", Box)])
def test_drawing_on_preview_saves_annotation(qtbot, window, tool_id, cls):
    window.editor.tool_buttons[tool_id].setChecked(True)
    preview = window.editor.preview
    r = preview.image_rect()
    _drag(qtbot, preview, r.topLeft() + QPoint(10, 10), r.center())
    step = window.doc.steps[0]
    assert len(step.annotations) == 1 and isinstance(step.annotations[0], cls)
    a = step.annotations[0]
    assert 0 <= a.x < 400 and a.w > 50  # converted to screenshot pixels (image is 800 px wide)
    data = json.loads((window.doc.folder / session.SESSION_FILE).read_text())
    assert data["steps"][0]["annotations"][0]["kind"] == tool_id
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
    window.editor.clear_btn.click()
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
