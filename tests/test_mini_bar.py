"""Mini mode (card 88): a slim always-on-top capture bar that replaces the main window for a while.

The screen grab and the region overlay are faked, as in test_gui.py / test_capture_flow.py.
"""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QObject, QPoint, QRect, QSettings, Qt, Signal
from PySide6.QtWidgets import QApplication, QMessageBox, QToolButton

from snapdoc import capture, window_info
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui import capture_flow as cf
from snapdoc.gui import main_window as mw
from snapdoc.gui import mini_bar, theme


class FakeRegion(QObject):
    selected = Signal(object, object)
    cancelled = Signal()

    def __init__(self, _flow):
        super().__init__()

    def start(self):
        self.selected.emit(Image.new("RGB", (10, 10)), Rect(1, 2, 10, 10))


@pytest.fixture(autouse=True)
def fakes(monkeypatch):
    img = Image.new("RGB", (40, 40))
    monkeypatch.setattr(cf, "HIDE_DELAY_MS", 0)
    monkeypatch.setattr(cf, "RegionCapture", FakeRegion)
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "grab", lambda monitor=0: img)
    monkeypatch.setattr(capture, "grab_rect", lambda rect: img)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    monkeypatch.setattr(window_info, "active_window", lambda: None)
    for name in ("warning", "critical", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda *a: None)
    monkeypatch.setattr(QApplication, "beep", staticmethod(lambda: None))


@pytest.fixture
def qs(tmp_path):
    return QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)


@pytest.fixture
def window(qtbot, tmp_path, qs):
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    yield w
    w.mini_bar.close()


def test_enter_hides_main_window(window):
    window.actions["mini"].trigger()  # the ⋯ menu item
    assert not window.isVisible()
    assert window.mini_bar.isVisible()
    flags = window.mini_bar.windowFlags()
    assert flags & Qt.WindowType.FramelessWindowHint and flags & Qt.WindowType.WindowStaysOnTopHint
    screen = QApplication.primaryScreen().availableGeometry()
    assert screen.contains(window.mini_bar.frameGeometry().center())  # first time: on the primary screen


def test_region_button_captures(qtbot, window):
    window.enter_mini()
    before = len(window.doc.steps)
    window.mini_bar.buttons["capture_region"].click()
    qtbot.waitUntil(lambda: len(window.doc.steps) == before + 1, timeout=3000)
    qtbot.waitUntil(lambda: window.mini_bar.isVisible() and not window.isVisible(), timeout=3000)
    assert "Steps 1" in window.mini_bar.steps_label.text()


def test_record_state_follows(window, monkeypatch):
    monkeypatch.setattr(window.recorder_flow, "start", lambda: None)  # no real mouse listener here
    monkeypatch.setattr(window.recorder_flow, "stop", lambda: None)
    window.enter_mini()
    button = window.mini_bar.buttons["record"]
    assert not button.isChecked()
    window.recorder_flow.toggled.emit(True)  # what F8 does
    assert button.isChecked()
    window.recorder_flow.toggled.emit(False)
    assert not button.isChecked()


def test_restore_shows_main_window(window):
    window.add_image(Image.new("RGB", (50, 50)), caption="a")
    current = window.steps_panel.current_id()
    window.enter_mini()
    window.mini_bar.restore_button.click()  # ⤢
    assert window.isVisible() and not window.mini_bar.isVisible()
    assert window.steps_panel.current_id() == current


def test_offscreen_position_reset(qtbot, window, qs):
    qs.setValue(mini_bar.POS_KEY, "99999,99999")  # a monitor was unplugged
    window.enter_mini()
    screen = QApplication.primaryScreen().availableGeometry()
    assert screen.intersects(window.mini_bar.frameGeometry())


def test_saved_position_is_kept_and_stored(window, qs):
    screen = QApplication.primaryScreen().availableGeometry()
    pos = QPoint(screen.left() + 20, screen.top() + 30)
    qs.setValue(mini_bar.POS_KEY, f"{pos.x()},{pos.y()}")
    window.enter_mini()
    assert window.mini_bar.pos() == pos
    window.mini_bar.move(pos + QPoint(5, 5))
    window.mini_bar.save_position()
    assert str(qs.value(mini_bar.POS_KEY)) == f"{pos.x() + 5},{pos.y() + 5}"


def test_clamp_helper():
    screens = [QRect(0, 0, 1000, 800)]
    size = (300, 40)
    assert mini_bar.clamp_to_screens(QPoint(10, 10), size, screens) == QPoint(10, 10)
    assert mini_bar.clamp_to_screens(QPoint(5000, 5000), size, screens) == QPoint(350, 0)
    assert mini_bar.clamp_to_screens(None, size, screens) == QPoint(350, 0)


def test_tooltips_and_tokens(window):
    bar = window.mini_bar
    buttons = bar.findChildren(QToolButton)
    assert buttons and all(b.toolTip() for b in buttons)
    assert (
        theme.tokens("light")["panel"] in bar.styleSheet()
        or theme.current_tokens()["panel"] in bar.styleSheet()
    )
    before = bar.styleSheet()
    other = "dark" if theme.saved_theme(window.qs) != "dark" else "light"
    window._set_theme(other)
    assert bar.styleSheet() != before
    assert theme.current_tokens()["panel"] in bar.styleSheet()
