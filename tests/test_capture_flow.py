"""CaptureFlow keeps the SnapDoc window where it was (card 53).

The flow hides the window for the screenshot; when it comes back it must have the same
geometry and state (normal / maximized). The screen grab and the region overlay are faked.
"""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from snapdoc import capture, window_info
from snapdoc.geometry import Rect
from snapdoc.gui import capture_flow as cf


class FakeRegion(QObject):
    """Stands in for the region overlay: `start()` immediately selects or cancels."""

    selected = Signal(object, object)
    cancelled = Signal()
    cancel = False

    def __init__(self, _flow):
        super().__init__()

    def start(self):
        if FakeRegion.cancel:
            self.cancelled.emit()
        else:
            self.selected.emit(Image.new("RGB", (10, 10)), Rect(1, 2, 10, 10))


@pytest.fixture(autouse=True)
def fakes(monkeypatch):
    img = Image.new("RGB", (20, 20))
    monkeypatch.setattr(cf, "HIDE_DELAY_MS", 0)
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "grab", lambda monitor=0: img)
    monkeypatch.setattr(capture, "grab_rect", lambda rect: img)
    monkeypatch.setattr(window_info, "active_window", lambda: None)
    monkeypatch.setattr(cf, "RegionCapture", FakeRegion)
    FakeRegion.cancel = False
    shown = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *a: shown.append(a[2]))
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: shown.append(a[2]))
    monkeypatch.setattr(QApplication, "beep", staticmethod(lambda: shown.append("beep")))
    return shown


def make_flow(qtbot, maximized: bool = False):
    win = QMainWindow()
    qtbot.addWidget(win)
    win.setGeometry(60, 50, 400, 300)  # fits the small offscreen screen (restoreGeometry keeps it on-screen)
    win.showMaximized() if maximized else win.show()
    qtbot.waitExposed(win)
    flow = cf.CaptureFlow(win, delay_s=lambda: 0, monitor=lambda: 0)
    return win, flow


def run(qtbot, flow, mode, **kw):
    flow.start(mode, **kw)
    qtbot.waitUntil(lambda: not flow.busy, timeout=3000)


def test_normal_window_keeps_geometry(qtbot):
    win, flow = make_flow(qtbot)
    before = (win.pos(), win.size(), win.screen())
    run(qtbot, flow, "region")
    assert win.isVisible() and not win.isMaximized()
    assert (win.pos(), win.size(), win.screen()) == before


@pytest.mark.parametrize("mode", ["full", "region", "repeat", "window"])
def test_maximized_window_stays_maximized(qtbot, mode):
    win, flow = make_flow(qtbot, maximized=True)
    flow.last_region = lambda: Rect(1, 2, 10, 10)
    assert win.isMaximized()
    run(qtbot, flow, mode)
    assert win.isVisible() and win.isMaximized()


def test_cancelled_region_restores_window(qtbot):
    FakeRegion.cancel = True
    win, flow = make_flow(qtbot, maximized=True)
    run(qtbot, flow, "region")
    assert win.isVisible() and win.isMaximized()
    win.showNormal()
    win.setGeometry(60, 50, 400, 300)
    before = (win.pos(), win.size())
    run(qtbot, flow, "region")
    assert (win.pos(), win.size()) == before and not win.isMaximized()


def test_error_restores_window(qtbot, monkeypatch, fakes):
    def boom(monitor=0):
        raise capture.CaptureError("no screen")

    monkeypatch.setattr(capture, "grab", boom)
    win, flow = make_flow(qtbot, maximized=True)
    run(qtbot, flow, "full")
    assert fakes == ["no screen"]
    assert win.isVisible() and win.isMaximized()


def test_minimized_hotkey_capture_stays_minimized(qtbot, fakes):
    win, flow = make_flow(qtbot)
    win.showMinimized()
    assert win.isMinimized()
    run(qtbot, flow, "full", from_hotkey=True)
    assert win.isMinimized()
    assert "beep" in fakes
    assert win.windowState() & Qt.WindowState.WindowMinimized
