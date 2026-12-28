"""CaptureFlow keeps the SnapDoc window where it was (card 53).

The flow hides the window for the screenshot; when it comes back it must have the same
geometry and state (normal / maximized). The screen grab and the region overlay are faked.
"""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QWidget
from shiboken6 import isValid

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


# ---------- saved hotkeys (card 77) ----------
class FakeSystem:
    """Stands in for hotkey_win.SystemHotkeys: refuses the keys named in `refuse`."""

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.bound: dict = {}
        self.on_press = None

    def register(self, bindings, on_press):
        self.on_press = on_press
        failed = {a: f"{k.text} is used by another app" for a, k in bindings.items() if k.text in self.refuse}
        self.bound = {a: k.text for a, k in bindings.items() if a not in failed}
        return failed

    def unregister_all(self):
        self.bound = {}


def saved_flow(qtbot, tmp_path, saved=None, system=None):
    from PySide6.QtCore import QSettings

    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    for action, text in (saved or {}).items():
        qs.setValue(f"hotkeys/{action}", text)
    win = QMainWindow()
    qtbot.addWidget(win)
    flow = cf.CaptureFlow(win, delay_s=lambda: 0, monitor=lambda: 0, qsettings=qs)
    flow.setup_hotkeys(global_hotkeys=system is not None, system=system)
    return win, flow


def shortcut_keys(flow):
    return {a: s.key().toString() for a, s in flow._shortcuts.items()}


def test_default_keys_unchanged(qtbot, tmp_path):
    _win, flow = saved_flow(qtbot, tmp_path)
    assert shortcut_keys(flow) == {
        "full": "F9",
        "region": "F10",
        "repeat_region": "Shift+F10",
        "window": "F11",
    }
    system = FakeSystem()
    _win, flow = saved_flow(qtbot, tmp_path, system=system)
    assert system.bound == {"full": "F9", "region": "F10", "repeat_region": "Shift+F10", "window": "F11"}


def test_saved_region_key_used(qtbot, tmp_path):
    _win, flow = saved_flow(qtbot, tmp_path, {"region": "Ctrl+Shift+2"})
    keys = shortcut_keys(flow)
    assert keys["region"] == "Ctrl+Shift+2"
    assert "F10" not in keys.values()
    system = FakeSystem()
    _win, flow = saved_flow(qtbot, tmp_path, {"region": "Ctrl+Shift+2"}, system=system)
    assert system.bound["region"] == "Ctrl+Shift+2"
    assert "F10" not in system.bound.values()


def test_apply_keeps_old_key_on_clash(qtbot, tmp_path):
    from snapdoc import hotkeys

    system = FakeSystem(refuse={"Ctrl+Shift+2"})
    _win, flow = saved_flow(qtbot, tmp_path, system=system)
    failed = flow.apply_hotkeys(
        {"region": hotkeys.parse("Ctrl+Shift+2"), "full": hotkeys.parse("Ctrl+Shift+1")}  # type: ignore[dict-item]
    )
    assert list(failed) == ["region"] and "Ctrl+Shift+2" in failed["region"]
    assert system.bound["region"] == "F10"  # old key still answers
    assert system.bound["full"] == "Ctrl+Shift+1"  # the other change applied
    assert flow.key_text("region") == "F10" and flow.key_text("full") == "Ctrl+Shift+1"


def test_apply_changes_window_shortcuts(qtbot, tmp_path):
    from snapdoc import hotkeys

    _win, flow = saved_flow(qtbot, tmp_path)
    assert flow.apply_hotkeys({"window": hotkeys.parse("Ctrl+Shift+4")}) == {}  # type: ignore[dict-item]
    assert shortcut_keys(flow)["window"] == "Ctrl+Shift+4"


def test_message_names_current_key(qtbot, tmp_path, fakes):
    _win, flow = saved_flow(qtbot, tmp_path, {"region": "Ctrl+Shift+2", "repeat_region": "Ctrl+Shift+3"})
    said = []
    flow.status.connect(said.append)
    flow.repeat_region()
    assert "Ctrl+Shift+2" in said[0] and "Ctrl+Shift+3" in said[0] and "F10" not in said[0]
    run(qtbot, flow, "repeat")
    assert "Ctrl+Shift+2" in fakes[-1] and "F10" not in fakes[-1]


# ---------- hotkey captures read the focused control (card 114) ----------
def _spy_flow(qtbot, monkeypatch, element=None):
    """A flow whose focus read is faked; `order` records what happened first."""
    from snapdoc import element_info
    from snapdoc.ui_element import ElementInfo

    order: list[str] = []
    el = element if element is not None else ElementInfo("Size", "drop-down")
    monkeypatch.setattr(element_info, "focused_element", lambda *a, **k: order.append("focus") or el)
    start = FakeRegion.start

    def start_spy(self):
        order.append("overlay")
        start(self)

    monkeypatch.setattr(FakeRegion, "start", start_spy)
    win, flow = make_flow(qtbot)
    got: list = []
    flow.captured.connect(lambda img, e: got.append(e))
    return flow, order, got, el


def test_focus_read_before_overlay(qtbot, monkeypatch):
    flow, order, got, el = _spy_flow(qtbot, monkeypatch)
    run(qtbot, flow, "region", from_hotkey=True)
    assert order == ["focus", "overlay"]
    assert got == [el]


def test_button_capture_has_no_focus_caption(qtbot, monkeypatch):
    flow, order, got, _ = _spy_flow(qtbot, monkeypatch)
    run(qtbot, flow, "region")  # started from SnapDoc's own button
    assert "focus" not in order
    assert got == [None]


def test_window_capture_still_uses_window_rect(qtbot, monkeypatch):
    flow, _, got, _ = _spy_flow(qtbot, monkeypatch)
    rects = []
    monkeypatch.setattr(capture, "grab_rect", lambda rect: rects.append(rect) or Image.new("RGB", (5, 5)))
    info = window_info.WindowInfo("Shop - Chrome", Rect(10, 20, 300, 200))
    monkeypatch.setattr(window_info, "active_window", lambda: info)
    run(qtbot, flow, "window", from_hotkey=True)
    assert rects == [Rect(10, 20, 300, 200)]
    assert len(got) == 1


# ---------- a failed capture never leaves SnapDoc hidden (card 124) ----------
FAILED_MESSAGE = "The screen capture failed. Please try again. Details are in the log."
# the call that blows up in each mode
BREAKS = {
    "full": (capture, "grab"),
    "repeat": (capture, "grab_rect"),
    "window": (window_info, "active_window"),
    "region": (FakeRegion, "start"),
}


def boom(*_args, **_kwargs):
    raise RuntimeError("boom-detail")


@pytest.mark.parametrize("mode", ["full", "repeat", "window", "region"])
def test_unexpected_error_restores_window(qtbot, monkeypatch, fakes, caplog, mode):
    overlays: list[QWidget] = []

    def half_started_overlay(self):  # one overlay is already on screen when it fails
        overlay = QWidget()
        overlay.show()
        overlays.append(overlay)
        self.overlays = [overlay]
        boom()

    owner, name = BREAKS[mode]
    monkeypatch.setattr(owner, name, half_started_overlay if mode == "region" else boom)
    win, flow = make_flow(qtbot, maximized=True)
    flow.last_region = lambda: Rect(1, 2, 10, 10)
    got: list = []
    flow.captured.connect(lambda *a: got.append(a))
    run(qtbot, flow, mode)
    assert win.isVisible() and win.isMaximized()
    assert fakes == [FAILED_MESSAGE]  # plain words: no traceback, no exception text
    assert got == [] and flow.region is None
    assert not any(isValid(o) and o.isVisible() for o in overlays)  # closed, maybe deleted
    logged = [r for r in caplog.records if r.name.startswith("snapdoc") and r.exc_info]
    assert logged and "boom-detail" in str(logged[0].exc_info[1])


@pytest.mark.parametrize("mode", ["full", "repeat", "window", "region"])
def test_capture_works_after_error(qtbot, monkeypatch, mode):
    win, flow = make_flow(qtbot)
    flow.last_region = lambda: Rect(1, 2, 10, 10)
    got: list = []
    flow.captured.connect(lambda *a: got.append(a))
    with monkeypatch.context() as broken:
        broken.setattr(*BREAKS[mode], boom)
        run(qtbot, flow, mode)
    run(qtbot, flow, mode)
    assert len(got) == 1
    assert win.isVisible()


def test_failed_minimized_hotkey_capture_brings_window_back(qtbot, monkeypatch, fakes):
    monkeypatch.setattr(capture, "grab", boom)
    win, flow = make_flow(qtbot)
    win.showMinimized()
    run(qtbot, flow, "full", from_hotkey=True)
    assert win.isVisible() and not win.isMinimized()
    assert fakes == [FAILED_MESSAGE]


def test_region_not_saved_still_delivers_screenshot(qtbot, caplog):
    class BrokenSettings:
        def setValue(self, *_args):
            boom()

    win, flow = make_flow(qtbot)
    flow.qs = BrokenSettings()  # type: ignore[assignment]
    got: list = []
    flow.captured.connect(lambda *a: got.append(a))
    run(qtbot, flow, "region")
    assert win.isVisible() and len(got) == 1
    assert any(r.exc_info for r in caplog.records if r.name.startswith("snapdoc"))
