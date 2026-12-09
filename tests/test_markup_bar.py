"""The mark-up bar: one row of icon tools, letter keys, undo/redo and the more menu."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QToolButton

from snapdoc.gui import icons, markup_bar
from snapdoc.gui.markup_bar import TOOL_KEYS
from snapdoc.gui.step_editor import StepEditor
from snapdoc.gui.tools import SelectTool, default_tools
from snapdoc.model import Step

ROW = ["select", "box", "ellipse", "line", "arrow", "highlight", "badge", "text", "redact", "crop"]


@pytest.fixture
def editor(qtbot, tmp_path):
    png = tmp_path / "a.png"
    Image.new("RGB", (400, 300), "white").save(png)
    ed = StepEditor()
    qtbot.addWidget(ed)
    ed.resize(1000, 600)
    ed.show()
    ed.set_step(Step(image_path=str(png)))
    ed.preview.setFocus()
    return ed


def test_row_order_and_groups(editor):
    assert set(editor.tool_buttons) == set(ROW)
    for b in editor.tool_buttons.values():
        assert isinstance(b, QToolButton)
        assert b.isCheckable() and (b.width(), b.height()) == (32, 32)
        assert b.focusPolicy() == Qt.TabFocus
        assert b.text() == ""
    # left to right: tools in the spec order, then the colour bar, then undo, redo, more
    xs = [editor.tool_buttons[i].x() for i in ROW]
    assert xs == sorted(xs)
    assert xs[-1] < editor.colour_bar.x() < editor.undo_btn.x() < editor.redo_btn.x() < editor.more_btn.x()
    assert editor.tool_buttons["box"].toolTip().startswith("Box (R): drag to draw a box")


def test_tool_keys_table_is_complete_and_unique():
    ids = {t.id for t in default_tools()}
    assert set(TOOL_KEYS) == ids
    keys = [k for k, _ in TOOL_KEYS.values()]
    assert len(set(keys)) == len(keys)
    assert sorted(keys) == sorted("VRELAHNTOC")
    for key, icon_name in TOOL_KEYS.values():
        assert len(key) == 1
        assert not icons.icon(icon_name, "#000000").isNull()
    assert markup_bar.TOOL_ORDER == ROW


@pytest.mark.parametrize("tool_id", ROW)
def test_key_selects_tool(qtbot, editor, tool_id):
    qtbot.keyClick(editor.preview, TOOL_KEYS[tool_id][0].lower())
    assert editor.active_tool().id == tool_id
    assert editor.tool_buttons[tool_id].isChecked()
    assert [i for i, b in editor.tool_buttons.items() if b.isChecked()] == [tool_id]


def test_same_key_or_escape_puts_tool_down(qtbot, editor):
    qtbot.keyClick(editor.preview, "r")
    qtbot.keyClick(editor.preview, "r")
    assert editor.active_tool() is None and not editor.tool_buttons["box"].isChecked()
    qtbot.keyClick(editor.preview, "r")
    qtbot.keyClick(editor.preview, Qt.Key_Escape)
    assert editor.active_tool() is None and not editor.tool_buttons["box"].isChecked()


def test_escape_with_selected_mark_only_deselects(qtbot, editor):
    qtbot.keyClick(editor.preview, "v")
    tool = editor.active_tool()
    assert isinstance(tool, SelectTool)
    tool.selected = 0
    qtbot.keyClick(editor.preview, Qt.Key_Escape)
    assert tool.selected is None and editor.active_tool() is tool
    qtbot.keyClick(editor.preview, Qt.Key_Escape)
    assert editor.active_tool() is None


def test_keys_ignored_while_typing_caption(qtbot, editor):
    editor.caption.setFocus()
    qtbot.keyClicks(editor.caption, "rectangle")
    assert editor.caption.text() == "rectangle"
    assert editor.active_tool() is None
    editor.notes["expected"].setFocus()
    qtbot.keyClicks(editor.notes["expected"], "arrow")
    assert editor.notes["expected"].text() == "arrow" and editor.active_tool() is None


def test_more_menu_clear_and_reset_crop(editor):
    texts = [a.text() for a in editor.more_btn.menu().actions()]
    assert texts == ["Clear marks", "Reset crop", "Find sensitive data", "Find sensitive data on all steps"]
    assert not editor.reset_crop_btn.isEnabled()
    seen = []
    editor.clearAnnotations.connect(lambda: seen.append("clear"))
    editor.resetCrop.connect(lambda: seen.append("reset"))
    editor.clear_btn.setEnabled(True)
    editor.clear_btn.trigger()
    editor.reset_crop_btn.setEnabled(True)
    editor.reset_crop_btn.trigger()
    assert seen == ["clear", "reset"]


def test_undo_redo_buttons_and_shortcuts(qtbot, editor):
    seen = []
    editor.undoRequested.connect(lambda: seen.append("undo"))
    editor.redoRequested.connect(lambda: seen.append("redo"))
    assert not editor.undo_btn.icon().isNull() and not editor.redo_btn.icon().isNull()
    assert editor.undo_btn.text() == "" and (editor.undo_btn.width(), editor.undo_btn.height()) == (32, 32)
    editor.undo_btn.click()
    editor.redo_btn.click()
    qtbot.keyClick(editor.preview, "z", Qt.ControlModifier)
    qtbot.keyClick(editor.preview, "y", Qt.ControlModifier)
    qtbot.keyClick(editor.preview, "z", Qt.ControlModifier | Qt.ShiftModifier)
    assert seen == ["undo", "redo", "undo", "redo", "redo"]


def test_status_buttons_have_glyph_and_property(editor):
    labels = {k: b.text() for k, b in editor.status_buttons.items()}
    assert labels == {"pass": "✓ Pass", "fail": "✕ Fail", "blocked": "– Blocked"}
    for k, b in editor.status_buttons.items():
        assert b.property("status") == k
    assert editor.info.property("role") == "caption"
    assert "#777" not in editor.info.styleSheet()
