"""Tests for the drawn toolbar icons (icons.py) and mark-up tool glyphs (tool_icons.py)."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtGui import QImage

from snapdoc.gui import icons, tool_icons
from snapdoc.gui import main_window as mw

OLD_NAMES = (
    "capture-full capture-region capture-window import up down delete watermark word pdf html json "
    "markdown new open theme"
).split()
NEW_NAMES = (
    "repeat record duplicate replace auto-fit capture-options export more undo redo clear-marks reset-crop"
).split()
TOOL_NAMES = "select box ellipse line arrow highlight badge text redact crop".split()
ALL_NAMES = list(icons.NAMES) + list(tool_icons.NAMES)


def _image(name: str, colour: str = "#000000") -> QImage:
    img = icons.icon(name, colour).pixmap(icons.SIZE, icons.SIZE).toImage()
    return img.convertToFormat(QImage.Format.Format_ARGB32)


def _pixels(img: QImage) -> bytes:
    return bytes(img.constBits())


def test_name_tables(qtbot):
    assert set(OLD_NAMES + NEW_NAMES) <= set(icons.NAMES)
    assert tuple(tool_icons.NAMES) == tuple(TOOL_NAMES)
    assert icons.STROKE == 5


@pytest.mark.parametrize("name", ALL_NAMES)
def test_all_names_render(qtbot, name):
    assert not icons.icon(name, "#123456").isNull()


def test_icons_are_distinct(qtbot):
    seen: dict[bytes, str] = {}
    for name in ALL_NAMES:
        key = _pixels(_image(name))
        assert key not in seen, f"{name} looks the same as {seen.get(key)}"
        seen[key] = name


@pytest.mark.parametrize("name", ALL_NAMES)
def test_icons_stay_inside_padding(qtbot, name):
    img = _image(name)
    edge = 4
    for x in range(icons.SIZE):
        for y in range(icons.SIZE):
            if edge <= x < icons.SIZE - edge and edge <= y < icons.SIZE - edge:
                continue
            assert img.pixelColor(x, y).alpha() < 128, (name, x, y)


@pytest.mark.parametrize("name", ALL_NAMES)
def test_icon_is_tinted(qtbot, name):
    img = _image(name, "#ff0000")
    visible = 0
    for x in range(icons.SIZE):
        for y in range(icons.SIZE):
            c = img.pixelColor(x, y)
            if c.alpha() > 0:
                visible += 1
                assert (c.red(), c.green(), c.blue()) == (255, 0, 0), (name, x, y)
    assert visible > 0


def test_unknown_name_is_empty(qtbot):
    assert icons.icon("no-such-icon", "#000000").isNull()


def test_toolbar_icons_are_unique(qtbot, tmp_path):
    ids = [s.icon for s in mw.MAIN_TOOLBAR if s.id != "new_capture"]  # it shows its default mode's icon
    assert len(set(ids)) == len(ids)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    assert all(not w.actions[s.id].icon().isNull() for s in mw.MAIN_TOOLBAR)
    by_id = {s.id: s.icon for s in mw.MAIN_TOOLBAR}
    assert by_id["capture_repeat"] == "repeat"
    assert by_id["record"] == "record"
    assert by_id["new_capture"] == "capture-region"
    assert by_id["more"] == "more"
