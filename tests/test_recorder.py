"""Recorder mode: click filtering, monitor lookup, captions and the flow with a fake click source."""

from __future__ import annotations

import threading
from types import SimpleNamespace

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, QThreadPool

from snapdoc import capture, recorder
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui import main_window as mw
from snapdoc.gui import recorder_flow as rf
from snapdoc.imaging.annotations import ClickMarker
from snapdoc.ui_element import ElementInfo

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


def test_caption_from_element():
    assert recorder.click_caption(ElementInfo("Add to Cart", "button")) == "Click \u201cAdd to Cart\u201d"
    assert recorder.click_caption(None) == "Click here"


def test_caption_source_hides_private_names():
    assert recorder.caption_source(ElementInfo("Add to Cart", "button")) == {
        "kind": "button",
        "name": "Add to Cart",
    }
    assert recorder.caption_source(None) is None
    assert recorder.caption_source(ElementInfo("secret", "text box", is_password=True)) is None
    assert recorder.caption_source(ElementInfo("jane@example.com", "link")) is None


def test_check_box_is_asked_again_after_half_a_second():
    seen, slept = [], []
    answers = iter(
        [ElementInfo("Agree", "check box", checked=None), ElementInfo("Agree", "check box", checked=False)]
    )

    def find(x, y):
        seen.append((x, y))
        return next(answers)

    info = recorder.look_up_element(5, 6, find, started=10.0, sleep=slept.append, now=lambda: 10.1)
    assert seen == [(5, 6), (5, 6)] and info.checked is False
    assert slept == [pytest.approx(0.4)]


def test_other_controls_are_asked_once():
    calls = []
    info = recorder.look_up_element(1, 2, lambda x, y: calls.append(1) or ElementInfo("OK", "button"), 0.0)
    assert len(calls) == 1 and info.name == "OK"


def test_lookup_deadline_fits_the_one_second_goal():
    assert recorder.LOOKUP_DEADLINE_MS < 1000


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
    deadlines: list = []

    def single_shot(ms, fn):  # the settle wait runs now; the lookup deadline waits for the test to fire it
        (fn() if ms == recorder.SETTLE_MS else deadlines.append(fn))

    monkeypatch.setattr(rf.QTimer, "singleShot", staticmethod(single_shot))
    monkeypatch.setattr(rf.element_info, "element_at", lambda x, y: None)
    monkeypatch.setattr(recorder, "is_supported", lambda platform=None: True)
    monkeypatch.setattr(capture, "check_supported", lambda: None)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MON1, MON2])
    monkeypatch.setattr(capture, "grab", lambda index=0: Image.new("RGB", (1920, 1080), "white"))
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    src = FakeSource()
    w.recorder_flow.source = src
    w.deadlines = deadlines
    yield w, src, clock
    w.recorder_flow.stop()


def _settle(qapp):
    """Let the lookup workers finish and deliver their answers to the GUI thread."""
    QThreadPool.globalInstance().waitForDone()
    qapp.processEvents()


def test_five_clicks_give_five_steps_with_markers(setup, qapp):
    w, src, clock = setup
    w.recorder_flow.start()
    points = [(100, 200), (300, 400), (500, 600), (700, 800), (900, 1000)]
    for x, y in points:
        clock.t += 1.0
        w.recorder_flow._on_click(x, y)
        _settle(qapp)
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


def test_fast_double_click_is_one_step(setup, qapp):
    w, _src, clock = setup
    w.recorder_flow.start()
    w.recorder_flow._on_click(100, 100)
    clock.t += 0.2
    w.recorder_flow._on_click(110, 100)
    _settle(qapp)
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


# ---------- captions from the clicked control (card 113) ----------
def _click(w, clock, qapp, x=100, y=200):
    clock.t += 1.0
    w.recorder_flow._on_click(x, y)
    _settle(qapp)


def test_click_caption_from_element(setup, qapp, monkeypatch):
    w, _src, clock = setup
    monkeypatch.setattr(rf.element_info, "element_at", lambda x, y: ElementInfo("Add to Cart", "button"))
    w.recorder_flow.start()
    _click(w, clock, qapp)
    step = w.doc.steps[0]
    assert step.caption == "Click \u201cAdd to Cart\u201d"
    assert w.doc.caption_source(step.id) == {"kind": "button", "name": "Add to Cart"}


def test_click_without_element(setup, qapp):
    w, _src, clock = setup
    w.recorder_flow.start()
    _click(w, clock, qapp)
    step = w.doc.steps[0]
    assert step.caption == "Click here"
    assert w.doc.caption_source(step.id) is None


def test_slow_lookup_still_adds_step(setup, qapp, monkeypatch):
    w, _src, clock = setup
    release = threading.Event()

    def slow(x, y):
        release.wait(5)  # stands for a lookup that takes 1 s
        return ElementInfo("Late", "button")

    monkeypatch.setattr(rf.element_info, "element_at", slow)
    w.recorder_flow.start()
    clock.t += 1.0
    w.recorder_flow._on_click(100, 200)
    assert w.doc.steps == []  # still waiting for the lookup
    for fire in w.deadlines:  # the deadline (under 1 s) passes
        fire()
    assert [s.caption for s in w.doc.steps] == ["Click here"]
    release.set()
    _settle(qapp)
    assert [s.caption for s in w.doc.steps] == ["Click here"]  # the late answer is dropped


def test_two_clicks_keep_their_captions(setup, qapp, monkeypatch):
    w, _src, clock = setup
    names = {(100, 200): "First", (300, 400): "Second"}
    monkeypatch.setattr(rf.element_info, "element_at", lambda x, y: ElementInfo(names[(x, y)], "button"))
    w.recorder_flow.start()
    clock.t += 1.0
    w.recorder_flow._on_click(100, 200)
    clock.t += 1.0
    w.recorder_flow._on_click(300, 400)
    _settle(qapp)
    assert sorted(s.caption for s in w.doc.steps) == ["Click \u201cFirst\u201d", "Click \u201cSecond\u201d"]
    for step in w.doc.steps:
        marker = step.annotations[0]
        assert step.caption.endswith("First\u201d" if marker.x == 100 else "Second\u201d")


def test_auto_caption_off(setup, qapp, monkeypatch):
    w, _src, clock = setup
    w.qs.setValue("auto_caption", False)
    monkeypatch.setattr(rf.element_info, "element_at", lambda x, y: ElementInfo("Add to Cart", "button"))
    w.recorder_flow.start()
    _click(w, clock, qapp)
    step = w.doc.steps[0]
    assert step.caption == "" and w.doc.caption_source(step.id) is None


def test_no_window_title_in_caption(setup, qapp, monkeypatch):
    from snapdoc import window_info

    w, _src, clock = setup
    monkeypatch.setattr(
        window_info, "active_window", lambda: SimpleNamespace(title="Quarterly Report - Excel")
    )
    w.recorder_flow.start()
    _click(w, clock, qapp)
    assert "Quarterly" not in w.doc.steps[0].caption and "Excel" not in w.doc.steps[0].caption
