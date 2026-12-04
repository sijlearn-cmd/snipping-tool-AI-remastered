"""Region capture overlay: crops in physical pixels, multi-screen matching, cancel."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QPoint, QRect, Qt

from snapdoc import capture
from snapdoc.geometry import MonitorInfo
from snapdoc.gui.region_selector import RegionCapture, RegionSelector


@pytest.fixture
def fake_capture(monkeypatch):
    calls = []

    def grab(monitor=0):
        calls.append(monitor)
        return Image.new("RGB", (1600, 1600), (30, 90, 160))

    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "grab", grab)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    return calls


def _drag(qtbot, widget, a: QPoint, b: QPoint):
    qtbot.mousePress(widget, Qt.LeftButton, pos=a)
    qtbot.mouseMove(widget, b)
    qtbot.mouseRelease(widget, Qt.LeftButton, pos=b)


def test_region_selector_crops_in_physical_pixels(qtbot):
    # A 200% screen: 500x400 logical, 1000x800 real pixels.
    img = Image.new("RGB", (1000, 800), "white")
    sel = RegionSelector(img, QRect(0, 0, 500, 400))
    qtbot.addWidget(sel)
    sel.show()
    with qtbot.waitSignal(sel.selected) as sig:
        _drag(qtbot, sel, QPoint(50, 40), QPoint(150, 140))
    assert sig.args[0].size == (200, 200)


def test_tiny_drag_is_ignored(qtbot):
    sel = RegionSelector(Image.new("RGB", (100, 100)), QRect(0, 0, 100, 100))
    qtbot.addWidget(sel)
    sel.show()
    with qtbot.assertNotEmitted(sel.selected):
        _drag(qtbot, sel, QPoint(10, 10), QPoint(12, 12))


def test_region_capture_end_to_end(qtbot, fake_capture):
    # Offscreen Qt screen is 800x800 logical; the mocked monitor is 1600x1600 px (like 200%).
    rc = RegionCapture()
    rc.start()
    assert fake_capture == [1]  # matched Qt's screen to mss monitor 1
    ov = rc.overlays[0]
    with qtbot.waitSignal(rc.selected) as sig:
        _drag(qtbot, ov, QPoint(100, 100), QPoint(300, 200))
    assert sig.args[0].size == (400, 200)
    assert rc.overlays == []  # overlays closed


def test_region_capture_escape_cancels(qtbot, fake_capture):
    rc = RegionCapture()
    rc.start()
    with qtbot.waitSignal(rc.cancelled):
        qtbot.keyClick(rc.overlays[0], Qt.Key_Escape)


def test_selected_also_reports_desktop_rectangle(qtbot):
    # Second monitor starting at x=1920; 200% scaling, so logical px count double.
    sel = RegionSelector(Image.new("RGB", (1000, 800)), QRect(0, 0, 500, 400), origin=(1920, 0))
    qtbot.addWidget(sel)
    sel.show()
    with qtbot.waitSignal(sel.selected) as sig:
        _drag(qtbot, sel, QPoint(50, 40), QPoint(150, 140))
    assert (sig.args[1].x, sig.args[1].y, sig.args[1].w, sig.args[1].h) == (2020, 80, 200, 200)


def test_selection_rectangle_uses_accent(qtbot, qapp):
    from PySide6.QtGui import QColor

    from snapdoc.gui import theme

    theme.apply_theme(qapp, "dark")
    try:
        sel = RegionSelector(Image.new("RGB", (400, 300), "white"), QRect(0, 0, 400, 300))
        qtbot.addWidget(sel)
        sel.show()
        sel.sel = QRect(50, 50, 100, 80)
        img = sel.grab().toImage()
        assert QColor(img.pixel(50, 90)).name() == theme.current_tokens()["accent"]
    finally:
        theme.apply_theme(qapp, "light")
