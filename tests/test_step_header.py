"""The step card header: heading, growing caption and result chips (card 83)."""

from __future__ import annotations

import pytest
from PySide6.QtCore import Qt

from snapdoc.gui import theme
from snapdoc.gui.step_header import StepHeader


@pytest.fixture
def header(qtbot):
    h = StepHeader()
    qtbot.addWidget(h)
    h.resize(500, 120)
    h.show()
    return h


def test_heading_step_of_total(header):
    header.set_position(1, 5)
    assert header.heading_text() == "Step 2 of 5"
    header.set_position(None, 0)
    assert header.heading_text() == ""


def test_caption_grows_to_three_lines(header):
    header.set_caption("Short")
    one = header.caption.height()
    assert header.caption.visible_lines() == 1
    header.set_caption("word " * 40)  # 200 characters
    assert header.caption.visible_lines() == 3
    assert header.caption.height() > one
    assert header.caption.horizontalScrollBar().maximum() == 0


def test_enter_finishes_without_newline(qtbot, header):
    got = []
    done = []
    header.captionEdited.connect(got.append)
    header.caption.editingFinished.connect(done.append)
    header.caption.setFocus()
    qtbot.keyClicks(header.caption, "Click Add")
    qtbot.keyClick(header.caption, Qt.Key_Return)
    assert "\n" not in header.caption.text()
    assert got[-1] == "Click Add"
    assert done == ["Click Add"]


def test_chip_toggle_and_colour(qtbot, header):
    seen = []
    header.statusChanged.connect(seen.append)
    fail = header.chips["fail"]
    fail.click()
    assert fail.isChecked() and seen == ["fail"]
    assert fail.lit_colour() == theme.current_tokens()["danger"]
    header.chips["pass"].click()
    assert not fail.isChecked() and seen[-1] == "pass"
    header.chips["pass"].click()
    assert seen[-1] == "" and not any(c.isChecked() for c in header.chips.values())


def test_retint(qtbot, header, qapp):
    theme.apply_theme(qapp, "light")
    light = header.chips["fail"].lit_colour()
    theme.apply_theme(qapp, "dark")
    try:
        assert header.chips["fail"].lit_colour() != light
        assert header.chips["fail"].lit_colour() == theme.current_tokens()["danger"]
    finally:
        theme.apply_theme(qapp, "light")
