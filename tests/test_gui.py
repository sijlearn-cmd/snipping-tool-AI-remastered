"""GUI smoke tests: the window runs offscreen and the screen capture is mocked.

`qtbot` comes from pytest-qt. It creates the QApplication and can click,
type and wait for signals like a user would. `monkeypatch` (built into pytest)
swaps a function for a fake one during a single test only.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtCore import QPoint, QRect, QSettings, Qt

from snapdoc import capture, session
from snapdoc.geometry import MonitorInfo
from snapdoc.gui import main_window as mw
from snapdoc.gui.region_selector import RegionCapture, RegionSelector


@pytest.fixture
def fake_capture(monkeypatch):
    """Replace the real screen grab with a generated image."""
    calls = []

    def grab(monitor=0):
        calls.append(monitor)
        return Image.new("RGB", (1600, 1600), (30, 90, 160))

    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "grab", grab)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    return calls


@pytest.fixture
def qsettings(tmp_path):
    return QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)


@pytest.fixture
def window(qtbot, tmp_path, qsettings, fake_capture):
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _session_json(w) -> dict:
    return json.loads((w.session_dir / session.SESSION_FILE).read_text())


def test_starts_with_empty_autosaved_session(window):
    assert window.list.count() == 0
    assert _session_json(window)["steps"] == []


def test_full_screen_capture_adds_step(qtbot, window, fake_capture):
    window.start_capture("full")
    qtbot.waitUntil(lambda: window.list.count() == 1, timeout=3000)
    assert fake_capture  # the mocked grab was used
    step = window.ordered_steps()[0]
    with Image.open(step.image_path) as im:
        assert im.size == (1600, 1600)  # stored at native resolution
    assert len(_session_json(window)["steps"]) == 1
    qtbot.waitUntil(window.isVisible)  # window comes back after capture


def test_caption_is_autosaved(qtbot, window):
    window.add_image(Image.new("RGB", (200, 100)))
    qtbot.keyClicks(window.caption, "Click Login")
    qtbot.waitUntil(lambda: _session_json(window)["steps"][0]["caption"] == "Click Login", timeout=3000)
    assert window.list.item(0).text() == "1. Click Login"


def test_session_reopens_on_next_launch(qtbot, tmp_path, qsettings, window):
    window.add_image(Image.new("RGB", (200, 100)), caption="first")
    window.f_title.setText("My run")
    window.close()  # flushes pending autosave
    again = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(again)
    assert again.list.count() == 1
    assert again.settings.title == "My run"
    assert again.ordered_steps()[0].caption == "first"


def test_reorder_and_delete(window):
    for c in ("a", "b", "c"):
        window.add_image(Image.new("RGB", (50, 50)), caption=c)
    window.list.setCurrentRow(2)
    window.move_selected(-1)
    assert [s.caption for s in window.ordered_steps()] == ["a", "c", "b"]
    window.list.clearSelection()
    window.list.setCurrentRow(0)  # one selected step -> no "are you sure?" dialog
    window.delete_selected()
    assert [s["caption"] for s in _session_json(window)["steps"]] == ["c", "b"]


def test_watermark_toggle_syncs_form(window):
    window.wm_action.setChecked(True)
    assert window.f_wm_on.isChecked() and window.settings.watermark_on
    assert window.preview.wm == window.settings.watermark_text


@pytest.mark.parametrize("kind", ["docx", "pdf"])
def test_export(monkeypatch, tmp_path, window, kind):
    window.add_image(Image.new("RGB", (400, 300), "white"), caption="x")
    out = tmp_path / f"out.{kind}"
    monkeypatch.setattr(mw.QFileDialog, "getSaveFileName", lambda *a, **k: (str(out), ""))
    opened = []
    monkeypatch.setattr(mw.QDesktopServices, "openUrl", lambda url: opened.append(url))
    window.export(kind)
    assert out.exists() and out.stat().st_size > 0
    assert opened


def test_capture_error_is_shown_not_crashed(monkeypatch, window):
    def refuse(*a, **k):
        raise capture.CaptureError(capture.WAYLAND_MSG)

    monkeypatch.setattr(capture, "check_supported", refuse)
    shown = []
    monkeypatch.setattr(mw.QMessageBox, "warning", lambda *a: shown.append(a[2]))
    window.start_capture("region")
    assert shown and "Wayland" in shown[0]
    assert window.isVisible() and not window._capturing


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


def test_region_capture_end_to_end(qtbot, window, fake_capture):
    # Offscreen Qt screen is 800x800 logical; the mocked monitor is 1600x1600 px (like 200%).
    rc = RegionCapture()
    rc.start()
    assert fake_capture == [1]  # matched Qt's screen to mss monitor 1
    ov = rc.overlays[0]
    with qtbot.waitSignal(rc.selected) as sig:
        _drag(qtbot, ov, QPoint(100, 100), QPoint(300, 200))
    assert sig.args[0].size == (400, 200)
    assert rc.overlays == []  # overlays closed


def test_region_capture_escape_cancels(qtbot, window):
    rc = RegionCapture()
    rc.start()
    with qtbot.waitSignal(rc.cancelled):
        qtbot.keyClick(rc.overlays[0], Qt.Key_Escape)


def test_damaged_last_session_falls_back_to_new(qtbot, tmp_path, qsettings, fake_capture):
    bad = tmp_path / "sessions" / "bad"
    bad.mkdir(parents=True)
    (bad / session.SESSION_FILE).write_text("not json")
    qsettings.setValue("last_session", str(bad))
    import snapdoc.gui.main_window as m

    shown = []
    orig = m.QMessageBox.warning
    m.QMessageBox.warning = lambda *a: shown.append(a[2])
    try:
        w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
        qtbot.addWidget(w)
    finally:
        m.QMessageBox.warning = orig
    assert shown and Path(w.session_dir) != bad
