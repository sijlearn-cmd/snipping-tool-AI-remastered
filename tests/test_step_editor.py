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


def test_details_beside_preview(editor):
    assert editor.details.parent() is None  # the main window places the panel beside the editor
    editor.set_position(1, 5)
    assert editor.header.heading_text() == "Step 2 of 5"


def test_restyle_marker_width_scaled(editor, monkeypatch):
    from snapdoc.colours import marker_width
    from snapdoc.imaging.annotations import Box, Marker

    got = []
    editor.annotationRestyled.connect(lambda i, c, w: got.append((i, c, w)))
    monkeypatch.setattr(editor, "selected_mark", lambda: (0, Marker([(0, 0), (4, 4)], width=18)))
    editor.colour_bar.set_width(4)  # "Medium"
    assert got == [(0, None, marker_width(4))] and marker_width(4) == 18
    got.clear()
    monkeypatch.setattr(editor, "selected_mark", lambda: (1, Box(0, 0, 5, 5)))
    editor.colour_bar.set_width(4)  # a box keeps the raw width
    assert got == [(1, None, 4)]
