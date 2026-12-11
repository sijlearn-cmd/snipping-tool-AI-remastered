"""The colour chip, its pop-over and the width menu (card 47)."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QColorDialog, QToolButton

from snapdoc.colours import (
    HIGHLIGHT_PALETTE,
    PALETTE,
    WIDTH_PRESETS,
    colour_name,
    contrast_ratio,
)
from snapdoc.gui import theme
from snapdoc.gui.colour_bar import ColourBar
from snapdoc.gui.tools import Style


@pytest.fixture
def bar(qtbot, tmp_path):
    b = ColourBar(Style(), QSettings(str(tmp_path / "c.ini"), QSettings.IniFormat))
    qtbot.addWidget(b)
    b.show()
    return b


def _shown(buttons):
    return [b for b in buttons if not b.isHidden()]


def test_chip_opens_popover_with_tool_palette(bar):
    bar.set_tool("box")
    bar.chip.click()
    assert bar.popover.isVisible()
    assert {c for c, b in bar.colour_buttons.items() if b.isVisibleTo(bar.popover)} == set(PALETTE)
    assert not any(b.isVisibleTo(bar.popover) for b in bar.highlight_buttons.values())
    bar.set_tool("highlight")
    bar.chip.click()
    assert {c for c, b in bar.highlight_buttons.items() if b.isVisibleTo(bar.popover)} == set(
        HIGHLIGHT_PALETTE
    )
    assert not any(b.isVisibleTo(bar.popover) for b in bar.colour_buttons.values())


def test_swatch_pick_closes_and_updates_recent(bar):
    picked = []
    bar.colourPicked.connect(picked.append)
    bar.chip.click()
    bar.colour_buttons["#1e88e5"].click()
    assert not bar.popover.isVisible()
    assert bar.style_.color == "#1e88e5" and picked == ["#1e88e5"]
    assert bar.recent.to_list() == ["#1e88e5"]
    bar.chip.click()
    assert len(_shown(bar.recent_buttons)) == 1 and bar.popover.recent_caption.isVisibleTo(bar.popover)


def test_highlight_tool_pick_sets_highlight_colour(bar):
    bar.set_tool("highlight")
    bar.chip.click()
    bar.highlight_buttons["#ff4081"].click()
    assert bar.style_.highlight_color == "#ff4081" and bar.style_.color != "#ff4081"


def test_recent_hidden_when_empty(bar):
    bar.chip.click()
    assert not bar.popover.recent_caption.isVisibleTo(bar.popover)


@pytest.mark.parametrize("text", ["#1e88e5", "1E88E5", " #1E88E5 "])
def test_hex_field_valid_and_invalid(bar, text):
    bar.chip.click()
    bar.popover.hex_edit.setText(text)
    QTest.keyClick(bar.popover.hex_edit, Qt.Key_Return)
    assert bar.style_.color == "#1e88e5"


def test_hex_field_invalid_changes_nothing(bar):
    before = bar.style_.color
    bar.chip.click()
    bar.popover.hex_edit.setText("zzz")
    QTest.keyClick(bar.popover.hex_edit, Qt.Key_Return)
    assert bar.style_.color == before and bar.recent.to_list() == []
    assert theme.current_tokens()["danger"] in bar.popover.hex_edit.styleSheet()
    assert bar.popover.isVisible()
    QTest.keyClicks(bar.popover.hex_edit, "a")
    assert bar.popover.hex_edit.styleSheet() == ""  # typing again clears the error


def test_custom_colour_uses_dialog(bar, monkeypatch):
    seen = []

    def fake(initial, *a, **k):
        seen.append(initial.name())
        return QColor("#123456")

    monkeypatch.setattr(QColorDialog, "getColor", fake)
    bar.chip.click()
    bar.more_btn.click()
    assert seen == ["#e53935"]  # opens on the current colour
    assert bar.style_.color == "#123456" and bar.recent.to_list() == ["#123456"]


@pytest.mark.parametrize(
    ("tool", "chip", "width"),
    [
        (None, False, False),
        ("select", False, False),
        ("box", True, True),
        ("ellipse", True, True),
        ("line", True, True),
        ("arrow", True, True),
        ("highlight", True, True),
        ("badge", True, False),
        ("text", True, False),
        ("redact", False, False),
        ("crop", False, False),
    ],
)
def test_visibility_follows_tool(bar, tool, chip, width):
    bar.set_tool(tool)
    assert (not bar.chip.isHidden(), not bar.width_btn.isHidden()) == (chip, width)


def test_selected_mark_shows_chip_and_width(bar):
    from snapdoc.imaging.annotations import Box

    bar.set_tool("select")
    bar.show_selection(Box(0, 0, 5, 5, color="#8e24aa", width=10))
    assert not bar.chip.isHidden() and not bar.width_btn.isHidden()
    assert bar.chip.colour == "#8e24aa" and bar.width_spin.value() == 10
    bar.show_selection(None)
    assert bar.chip.isHidden() and bar.width_btn.isHidden()


def test_swatches_named_and_24px(bar):
    for c, b in {**bar.colour_buttons, **bar.highlight_buttons}.items():
        assert (b.width(), b.height()) == (24, 24)
        assert b.toolTip() == b.accessibleName() == colour_name(c)
    bar.recent.use("#123456")
    bar._refresh()
    assert bar.recent_buttons[0].toolTip() == "#123456"


@pytest.mark.parametrize("name", ["light", "dark"])
def test_selected_swatch_ring_is_visible(bar, name):
    theme.apply_theme(QApplication.instance(), name)
    bar.colour_buttons["#ffffff"].setChecked(True)
    img = bar.colour_buttons["#ffffff"].grab().toImage()
    t = theme.current_tokens()
    assert img.pixelColor(1, 12).name() == QColor(t["text"]).name()  # outer ring on the swatch edge
    assert img.pixelColor(3, 12).name() == QColor(t["panel"]).name()  # 2 px gap inside it
    theme.apply_theme(QApplication.instance(), "light")


def test_keyboard_navigation_and_escape(bar):
    bar.chip.click()
    first = bar.colour_buttons[PALETTE[0]]
    first.setFocus()
    QTest.keyClick(bar.popover, Qt.Key_Right)
    assert bar.colour_buttons[PALETTE[1]].hasFocus()
    QTest.keyClick(bar.popover, Qt.Key_Down)
    assert bar.colour_buttons[PALETTE[6]].hasFocus()  # 5 per row
    QTest.keyClick(bar.popover, Qt.Key_Left)
    assert bar.colour_buttons[PALETTE[5]].hasFocus()
    QTest.keyClick(bar.popover, Qt.Key_Return)  # Enter picks
    assert bar.style_.color == PALETTE[5] and not bar.popover.isVisible()
    before = bar.style_.color
    bar.chip.click()
    QTest.keyClick(bar.popover, Qt.Key_Escape)
    assert not bar.popover.isVisible() and bar.style_.color == before


def test_width_presets_menu(bar):
    labels = [a.text() for a in bar.width_btn.menu().actions()]
    assert labels[: len(WIDTH_PRESETS)] == [f"{n} {px} px" for n, px in WIDTH_PRESETS]
    assert labels[-1].startswith("Custom")
    thick = bar.width_btn.menu().actions()[2]
    picked = []
    bar.widthPicked.connect(picked.append)
    thick.trigger()
    assert bar.style_.width == 6 and picked == [6]
    assert [a.isChecked() for a in bar.width_btn.menu().actions()] == [False, False, True, False, False]
    bar.width_spin.setValue(7)  # not a preset: only Custom is checked
    assert [a.isChecked() for a in bar.width_btn.menu().actions()] == [False] * 4 + [True]


def test_width_custom_uses_dialog(bar, monkeypatch):
    from PySide6.QtWidgets import QInputDialog

    monkeypatch.setattr(QInputDialog, "getInt", lambda *a, **k: (13, True))
    bar.width_btn.menu().actions()[-1].trigger()
    assert bar.style_.width == 13
    monkeypatch.setattr(QInputDialog, "getInt", lambda *a, **k: (3, False))  # cancelled
    bar.width_btn.menu().actions()[-1].trigger()
    assert bar.style_.width == 13


def test_chip_and_width_button_are_toolbuttons(bar):
    assert isinstance(bar.chip, QToolButton) and isinstance(bar.width_btn, QToolButton)


# ---------- card 52: solid pop-over ----------
def _open_in_theme(bar, name):
    theme.apply_theme(QApplication.instance(), name)
    bar.chip.click()
    return bar.popover


@pytest.fixture
def restore_light():
    yield
    theme.apply_theme(QApplication.instance(), "light")


@pytest.mark.parametrize("name", ["light", "dark"])
def test_popover_background_is_opaque_panel(bar, name, restore_light):
    pop = _open_in_theme(bar, name)
    img = pop.grab().toImage()
    panel = QColor(theme.current_tokens()["panel"])
    for x, y in [(6, 6), (img.width() // 2, 6), (img.width() - 7, img.height() - 7), (6, img.height() - 7)]:
        c = img.pixelColor(x, y)
        assert c.alpha() == 255 and c.rgb() == panel.rgb(), (x, y, c.name())
    edge = img.pixelColor(img.width() // 2, 0)  # 1 px border row
    assert edge.alpha() == 255 and edge.rgb() == QColor(theme.current_tokens()["border"]).rgb()
    assert not pop.testAttribute(Qt.WA_TranslucentBackground)


@pytest.mark.parametrize("name", ["light", "dark"])
def test_popover_text_contrast(bar, name, restore_light):
    pop = _open_in_theme(bar, name)
    t = theme.current_tokens()
    assert contrast_ratio(t["muted"], t["panel"]) >= 4.5  # "Colour" and "Recent"
    assert contrast_ratio(t["text"], t["panel"]) >= 4.5  # "Custom colour…" and hex text
    css = pop.styleSheet()
    assert f"QLabel{{color:{t['muted']}" in css and f"QToolButton{{color:{t['text']}" in css
    assert f"QLineEdit{{background:{t['panel']};color:{t['text']}" in css


def test_popover_follows_theme_switch(bar, restore_light):
    light = _open_in_theme(bar, "light").grab().toImage().pixelColor(6, 6)
    bar.popover.close()
    dark = _open_in_theme(bar, "dark").grab().toImage().pixelColor(6, 6)
    assert light.rgb() == QColor(theme.LIGHT["panel"]).rgb()
    assert dark.rgb() == QColor(theme.DARK["panel"]).rgb()


def test_invalid_hex_keeps_popover_opaque(bar):
    bar.chip.click()
    bar.popover.hex_edit.setText("zzz")
    QTest.keyClick(bar.popover.hex_edit, Qt.Key_Return)
    assert theme.current_tokens()["danger"] in bar.popover.hex_edit.styleSheet()
    c = bar.popover.grab().toImage().pixelColor(6, 6)
    assert c.alpha() == 255 and c.rgb() == QColor(theme.current_tokens()["panel"]).rgb()


def _checked(bar):
    return [a.isChecked() for a in bar.width_btn.menu().actions()]


def test_marker_width_menu_shows_preset(bar):
    from snapdoc.colours import marker_width
    from snapdoc.imaging.annotations import Marker

    bar.set_tool("select")
    bar.show_selection(Marker([(0, 0), (5, 5)], width=marker_width(4)))  # what the pen draws for Medium
    assert _checked(bar) == [False, True, False, False, False]


def test_other_marks_width_unchanged(bar):
    from snapdoc.imaging.annotations import Box

    bar.set_tool("select")
    bar.show_selection(Box(0, 0, 5, 5, color="#8e24aa", width=6))
    assert _checked(bar) == [False, False, True, False, False]
    assert bar.width_spin.value() == 6


def test_unmatched_width_no_check(bar):
    from snapdoc.imaging.annotations import Marker

    bar.set_tool("select")
    bar.show_selection(Marker([(0, 0), (5, 5)], width=20))  # no preset draws 20 px
    assert not any(_checked(bar))
