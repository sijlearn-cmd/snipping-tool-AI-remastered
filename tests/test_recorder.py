"""Recorder mode: click filtering, monitor lookup, captions and the flow with a fake click source."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from PIL import Image
from PySide6.QtCore import QSettings

from snapdoc import capture, recorder
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui import main_window as mw
from snapdoc.gui import recorder_flow as rf
from snapdoc.imaging.annotations import ClickMarker

MON1 = MonitorInfo(1, 0, 0, 1920, 1080)
MON2 = MonitorInfo(2, -1280, 0, 1280, 1024)  # a monitor to the left has negative x


# ---------- pure rules ----------
def test_debounce_ignores_clicks_within_700_ms():
    f = recorder.ClickFilter()
    assert f.accept(10, 10, now=100.0)
    assert not f.accept(10, 10, now=100.5)
    assert f.accept(10, 10, now=100.8)


def test_ignored_click_does_not_restart_the_clock():
    f = recorder.ClickFilter()
    f.accept(1, 1, 100.0)
    f.accept(1, 1, 100.6)  # ignored
    assert f.accept(1, 1, 100.75)  # 0.75 s after the *captured* click


def test_clicks_on_own_window_are_ignored():
    f = recorder.ClickFilter(lambda: [Rect(100, 100, 400, 300)])
    assert not f.accept(150, 150, now=1.0)
    assert f.accept(600, 150, now=2.0)  # right of the window
    assert f.accept(150, 50, now=3.0)  # above it


def test_own_click_does_not_start_the_debounce():
    f = recorder.ClickFilter(lambda: [Rect(0, 0, 50, 50)])
    f.accept(10, 10, now=1.0)
    assert f.accept(500, 500, now=1.1)


def test_monitor_from_point():
    mons = [MON1, MON2]
    assert recorder.monitor_for_point((5, 5), mons) == MON1
    assert recorder.monitor_for_point((-10, 500), mons) == MON2
    assert recorder.monitor_for_point((1920, 5), mons) is None  # just outside


def test_marker_position_is_relative_to_the_monitor_and_scaled():
    assert recorder.marker_position((-1180, 100), MON2, (1280, 1024)) == (100, 100)
    assert recorder.marker_position((960, 540), MON1, (3840, 2160)) == (1920, 1080)  # 200% screen
    assert recorder.marker_position((5000, 5), MON1, (1920, 1080)) is None


def test_caption():
    assert recorder.click_caption("Checkout - Google Chrome") == "Click in Checkout"
    assert recorder.click_caption("") == "Click"
    assert recorder.click_caption(None) == "Click"


def test_only_windows_is_supported():
    assert recorder.is_supported("win32")
    assert not recorder.is_supported("linux")
    assert not recorder.is_supported("darwin")


# ---------- the flow, with a fake mouse hook ----------
class FakeSource:
    def __init__(self):
        self.on_click = None
        self.running = False

    def start(self, on_click):
        self.on_click, self.running = on_click, True

    def stop(self):
        self.running = False


@pytest.fixture
def setup(tmp_path, qapp, monkeypatch):
    clock = SimpleNamespace(t=1000.0)
    monkeypatch.setattr(rf, "time", SimpleNamespace(monotonic=lambda: clock.t))
    monkeypatch.setattr(rf.QTimer, "singleShot", staticmethod(lambda _ms, fn: fn()))  # no waiting
    monkeypatch.setattr(recorder, "is_supported", lambda platform=None: True)
    monkeypatch.setattr(capture, "check_supported", lambda: None)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MON1, MON2])
    monkeypatch.setattr(capture, "grab", lambda index=0: Image.new("RGB", (1920, 1080), "white"))
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    src = FakeSource()
    w.recorder_flow.source = src
    yield w, src, clock
    w.recorder_flow.stop()


def test_five_clicks_give_five_steps_with_markers(setup):
    w, src, clock = setup
    w.recorder_flow.start()
    points = [(100, 200), (300, 400), (500, 600), (700, 800), (900, 1000)]
    for x, y in points:
        clock.t += 1.0
        w.recorder_flow._on_click(x, y)
    steps = w.doc.steps
    assert len(steps) == 5
    for step, (x, y) in zip(steps, points, strict=True):
        marker = step.annotations[0]
        assert isinstance(marker, ClickMarker) and (marker.x, marker.y) == (x, y)
        assert step.caption.startswith("Click")
    assert "5 steps" in w.recorder_flow.indicator.text()


def test_clicks_inside_snapdoc_add_nothing(setup):
    w, _src, clock = setup
    w.recorder_flow.start()
    w.recorder_flow.filter.own_rects = lambda: [Rect(0, 0, 800, 600)]
    clock.t += 1
    w.recorder_flow._on_click(100, 100)
    assert w.doc.steps == []


def test_fast_double_click_is_one_step(setup):
    w, _src, clock = setup
    w.recorder_flow.start()
    w.recorder_flow._on_click(100, 100)
    clock.t += 0.2
    w.recorder_flow._on_click(110, 100)
    assert len(w.doc.steps) == 1


def test_f8_toggles_and_the_button_follows(setup):
    w, src, _clock = setup
    flow = w.recorder_flow
    flow.toggle()
    assert flow.recording and src.running and w.actions["record"].isChecked()
    assert not flow.indicator.isHidden()
    flow.toggle()
    assert not flow.recording and not src.running and not w.actions["record"].isChecked()
    assert flow.indicator.isHidden()


def test_toolbar_button_starts_and_stops(setup):
    w, src, _clock = setup
    w.actions["record"].setChecked(True)
    assert w.recorder_flow.recording
    w.actions["record"].setChecked(False)
    assert not w.recorder_flow.recording and not src.running


def test_clicks_after_stopping_are_ignored(setup):
    w, _src, clock = setup
    w.recorder_flow.start()
    w.recorder_flow.stop()
    clock.t += 1
    w.recorder_flow._on_click(100, 100)
    assert w.doc.steps == []


def test_unsupported_system_explains_and_does_not_record(setup, monkeypatch):
    w, src, _clock = setup
    shown = []
    monkeypatch.setattr(recorder, "is_supported", lambda platform=None: False)
    monkeypatch.setattr(rf.QMessageBox, "information", lambda *a: shown.append(a[-1]))
    w.actions["record"].setChecked(True)
    assert shown == [recorder.NOT_SUPPORTED_MSG]
    assert not w.recorder_flow.recording and not src.running
    assert not w.actions["record"].isChecked()


def test_record_key_from_settings(setup, tmp_path):
    from snapdoc import hotkeys

    w, src, _clock = setup
    flow = w.recorder_flow
    assert flow.key_text() == "F8"  # nothing saved: default

    class FakeSystem:
        def __init__(self):
            self.bound, self.press = {}, None

        def register(self, bindings, on_press):
            self.bound = {a: k.text for a, k in bindings.items()}
            self.press = on_press
            return {}

        def unregister_all(self):
            pass

    w.qs.setValue("hotkeys/record", "Ctrl+Shift+5")
    flow2 = rf.RecorderFlow(w, source=src)
    system = FakeSystem()
    flow2.setup_hotkey(True, system=system)
    assert system.bound == {"record": "Ctrl+Shift+5"}
    said = []
    flow2.status.connect(said.append)
    system.press("record")  # the key press arrives by signal, in the GUI thread here
    assert flow2.recording and "Ctrl+Shift+5" in said[-1]
    system.press("record")
    assert not flow2.recording
    assert flow2.apply_hotkeys({"record": hotkeys.parse("Ctrl+Shift+6")}) == {}  # type: ignore[dict-item]
    assert system.bound == {"record": "Ctrl+Shift+6"} and flow2.key_text() == "Ctrl+Shift+6"
