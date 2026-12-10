"""The step editor's zoom row and result fields (card 55)."""

from __future__ import annotations

import pytest

from snapdoc.gui.step_editor import StepEditor


@pytest.fixture
def editor(qtbot):
    ed = StepEditor()
    qtbot.addWidget(ed)
    ed.show()
    return ed


def test_info_and_zoom_share_one_row(editor):
    info_y = editor.info.mapTo(editor, editor.info.rect().center()).y()
    zoom_y = editor.zoom_buttons["fit"].mapTo(editor, editor.zoom_buttons["fit"].rect().center()).y()
    assert abs(info_y - zoom_y) <= 6
    assert editor.info.geometry().right() < editor.zoom_buttons["out"].geometry().left()


def test_zoom_buttons_are_flat(editor):
    assert all(b.isFlat() for b in editor.zoom_buttons.values())


def test_short_placeholders(editor):
    assert editor.notes["expected"].placeholderText() == "Expected result"
    assert editor.notes["actual"].placeholderText() == "Actual result"


def test_header_above_preview(editor):
    assert editor.header.geometry().bottom() <= editor.preview.geometry().top()
    editor.set_position(1, 5)
    assert editor.header.heading_text() == "Step 2 of 5"
