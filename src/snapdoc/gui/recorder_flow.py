"""Recorder mode: every left click outside SnapDoc becomes a step with a click marker.

pynput reports clicks from another thread; a Qt signal hands them to the GUI thread. There the
filter rules (`snapdoc.recorder`) decide, a short timer lets the clicked app react, then we grab
that monitor and add the step. The saved record key (default F8, or the toolbar button) starts and stops it.
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QLabel, QMessageBox

from snapdoc import APP_NAME, capture, element_info, hotkey_win, hotkeys, recorder
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui.theme import set_role
from snapdoc.imaging.annotations import ClickMarker
from snapdoc.ui_element import ElementInfo

if TYPE_CHECKING:
    from snapdoc.gui.main_window import MainWindow


class _Bridge(QObject):
    """Signals that may be emitted from the pynput threads."""

    clicked = Signal(int, int)
    toggle = Signal()


class _Found(QObject):
    done = Signal(int, object)  # token, ElementInfo | None


class _Lookup(QRunnable):
    """Finds the clicked control off the GUI thread (never inside the pynput callback)."""

    def __init__(self, signals: _Found, token: int, x: int, y: int, started: float) -> None:
        super().__init__()
        self.signals, self.token, self.x, self.y, self.started = signals, token, x, y, started

    def run(self) -> None:
        info = recorder.look_up_element(self.x, self.y, element_info.element_at, self.started)
        self.signals.done.emit(self.token, info)


@dataclass
class _Pending:
    """One click waiting for its screen grab and its control lookup."""

    x: int
    y: int
    img: Any = None
    mon: MonitorInfo | None = None
    info: ElementInfo | None = None
    found: bool = False  # the lookup answered
    expired: bool = False  # the deadline passed: add the step without the control


class RecorderFlow(QObject):
    toggled = Signal(bool)  # recording started (True) or stopped / refused (False)
    status = Signal(str)

    def __init__(self, window: MainWindow, source: recorder.ClickSource | None = None):
        super().__init__(window)
        self.w = window
        self.source = source or recorder.PynputClickSource()
        self.filter = recorder.ClickFilter(self._own_rects)
        self.recording = False
        self.count = 0  # steps added in this recording
        self._token = 0  # one per accepted click; answers for a step already added are dropped
        self._pending: dict[int, _Pending] = {}
        self._found = _Found(self)
        self._found.done.connect(self._on_found)
        self._hotkey: Any = None
        self._system: Any = None  # Windows RegisterHotKey object (or a test fake)
        self._shortcut: QShortcut | None = None
        self.key = self._saved_key()
        self._bridge = _Bridge()
        self._bridge.clicked.connect(self._on_click)
        self._bridge.toggle.connect(self.toggle)
        self.indicator = QLabel()
        set_role(self.indicator, "danger")
        self.indicator.hide()
        window.statusBar().addPermanentWidget(self.indicator)

    # ---------- record key ----------
    def _saved_key(self) -> hotkeys.Hotkey:
        qs = getattr(self.w, "qs", None)
        values = {"record": str(qs.value("hotkeys/record", ""))} if qs is not None else {}
        return hotkeys.load(values)["record"]

    def key_text(self) -> str:
        """The key now bound to start/stop, as text ("F8")."""
        return self.key.text

    def setup_hotkey(self, global_hotkey: bool = True, system: Any = None) -> None:
        """Register the saved key: Windows system hotkey, else pynput, else a window shortcut.

        `system` lets a test hand in a fake with `register(bindings, on_press)` and `unregister_all()`.
        """
        if global_hotkey:
            if system is None and hotkey_win.supported():
                system = hotkey_win.SystemHotkeys()
            if system is not None:
                self._system = system
                failed = system.register({"record": self.key}, lambda _action: self._bridge.toggle.emit())
                if failed:
                    self.status.emit(f"Recording key not set: {failed['record']}")
                return
            if self._start_pynput(self.key):
                return
        self._shortcut = QShortcut(
            QKeySequence(self.key.text), self.w, activated=self.toggle
        )  # needs SnapDoc focus

    def _start_pynput(self, key: hotkeys.Hotkey) -> bool:
        try:
            from pynput import keyboard

            self._hotkey = keyboard.GlobalHotKeys({hotkeys.to_pynput(key): self._bridge.toggle.emit})
            self._hotkey.daemon = True
            self._hotkey.start()
            return True
        except Exception:
            self._hotkey = None
            return False

    def apply_hotkeys(self, bindings: Mapping[str, hotkeys.Hotkey]) -> dict[str, str]:
        """Switch the record key. Returns {"record": reason} if refused; the old key keeps working."""
        new = bindings.get("record", self.key)
        failed: dict[str, str] = {}
        if self._system is not None:
            failed = dict(self._system.register({"record": new}, lambda _action: self._bridge.toggle.emit()))
            if failed:
                new = self.key
                self._system.register({"record": new}, lambda _action: self._bridge.toggle.emit())
        elif self._shortcut is not None:
            self._shortcut.setKey(QKeySequence(new.text))
        else:
            self._stop_pynput()
            self._start_pynput(new)
        self.key = new
        return failed

    def _stop_pynput(self) -> None:
        if self._hotkey:
            try:
                self._hotkey.stop()
            except Exception:
                pass

    def shutdown(self) -> None:
        self.stop()
        self._stop_pynput()
        if self._system is not None:
            try:
                self._system.unregister_all()
            except Exception:
                pass

    # ---------- start / stop (both are safe to call twice) ----------
    def toggle(self) -> None:
        self.stop() if self.recording else self.start()

    def start(self) -> None:
        if self.recording:
            return
        if not recorder.is_supported():
            self.toggled.emit(False)  # un-press the toolbar button
            QMessageBox.information(self.w, APP_NAME, recorder.NOT_SUPPORTED_MSG)
            return
        try:
            capture.check_supported()
            self.source.start(self._bridge.clicked.emit)
        except Exception as e:
            self.toggled.emit(False)
            QMessageBox.warning(self.w, APP_NAME, f"Couldn't start recording:\n{e}")
            return
        self.recording = True
        self.count = 0
        self.filter.reset()
        self._update_indicator()
        self.toggled.emit(True)
        self.status.emit(f"Recording: click through your flow. Press {self.key_text()} to stop.")

    def stop(self) -> None:
        if not self.recording:
            return
        self.recording = False
        self._pending.clear()
        self.source.stop()
        self._update_indicator()
        self.toggled.emit(False)
        self.status.emit(f"Recording stopped: {self.count} step{'s' if self.count != 1 else ''} added.")

    def _update_indicator(self) -> None:
        self.indicator.setVisible(self.recording)
        self.indicator.setText(f"● Recording: {self.count} step{'s' if self.count != 1 else ''}")

    # ---------- one click ----------
    def _own_rects(self) -> list[Rect]:
        """SnapDoc's window in desktop pixels, so clicks on it are ignored (none while minimized)."""
        win = self.w
        if not win.isVisible() or win.isMinimized():
            return []
        g, dpr = win.frameGeometry(), win.devicePixelRatioF()
        return [Rect(round(g.x() * dpr), round(g.y() * dpr), round(g.width() * dpr), round(g.height() * dpr))]

    def _auto_caption(self) -> bool:
        qs = getattr(self.w, "qs", None)
        return bool(qs.value("auto_caption", True, type=bool)) if qs is not None else True

    def _on_click(self, x: int, y: int) -> None:
        if not (self.recording and self.filter.accept(x, y, time.monotonic())):
            return
        self._token += 1
        token, pending = self._token, _Pending(x, y)
        self._pending[token] = pending
        if self._auto_caption():  # look up at once: the click may close a menu before the grab
            QThreadPool.globalInstance().start(_Lookup(self._found, token, x, y, time.monotonic()))
            QTimer.singleShot(recorder.LOOKUP_DEADLINE_MS, lambda: self._expire(token))
        else:
            pending.found = True
        QTimer.singleShot(recorder.SETTLE_MS, lambda: self._grab(token))

    def _grab(self, token: int) -> None:
        p = self._pending.get(token)
        if p is None or not self.recording:
            return
        mon = recorder.monitor_for_point((p.x, p.y), capture.list_monitors())
        if mon is None:
            del self._pending[token]
            return
        try:
            p.img, p.mon = capture.grab(mon.index), mon
        except capture.CaptureError as e:
            del self._pending[token]
            self.status.emit(str(e))
            return
        self._finish_if_ready(token)

    def _on_found(self, token: int, info: ElementInfo | None) -> None:
        if p := self._pending.get(token):  # else: the step was added already, drop the late answer
            p.info, p.found = info, True
            self._finish_if_ready(token)

    def _expire(self, token: int) -> None:
        if p := self._pending.get(token):
            p.expired = True
            self._finish_if_ready(token)

    def _finish_if_ready(self, token: int) -> None:
        p = self._pending[token]
        if p.img is not None and p.mon is not None and (p.found or p.expired):
            del self._pending[token]
            self.add_step(p.img, (p.x, p.y), p.mon, p.info)

    def add_step(self, img, point: tuple[int, int], mon: MonitorInfo, info: ElementInfo | None) -> None:
        """Store the grabbed screen as a new step with a marker where the click was."""
        pos = recorder.marker_position(point, mon, img.size)
        if pos is None:
            return
        w = self.w
        try:
            auto = self._auto_caption()
            step = w.doc.add_image(
                img,
                recorder.click_caption(info) if auto else "",
                recorder.caption_source(info) if auto else None,
            )
        except OSError as e:
            self.status.emit(f"Couldn't save the screenshot: {e}")
            return
        w.doc.add_annotation(step.id, ClickMarker(pos[0], pos[1]))
        w.step_flow.refresh(step.id)
        w.save_session()
        self.count += 1
        self._update_indicator()
