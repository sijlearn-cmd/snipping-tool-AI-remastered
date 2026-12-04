"""Recorder mode: every left click outside SnapDoc becomes a step with a click marker.

pynput reports clicks from another thread; a Qt signal hands them to the GUI thread. There the
filter rules (`snapdoc.recorder`) decide, a short timer lets the clicked app react, then we grab
that monitor and add the step. F8 (or the toolbar button) starts and stops it.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QLabel, QMessageBox

from snapdoc import APP_NAME, capture, recorder, window_info
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui.theme import set_role
from snapdoc.imaging.annotations import ClickMarker

if TYPE_CHECKING:
    from snapdoc.gui.main_window import MainWindow


class _Bridge(QObject):
    """Signals that may be emitted from the pynput threads."""

    clicked = Signal(int, int)
    toggle = Signal()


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
        self._hotkey = None
        self._bridge = _Bridge()
        self._bridge.clicked.connect(self._on_click)
        self._bridge.toggle.connect(self.toggle)
        self.indicator = QLabel()
        set_role(self.indicator, "danger")
        self.indicator.hide()
        window.statusBar().addPermanentWidget(self.indicator)

    # ---------- F8 ----------
    def setup_hotkey(self, global_hotkey: bool = True) -> None:
        try:
            if not global_hotkey:
                raise RuntimeError("global hotkeys disabled")
            from pynput import keyboard

            self._hotkey = keyboard.GlobalHotKeys({"<f8>": self._bridge.toggle.emit})
            self._hotkey.daemon = True
            self._hotkey.start()
        except Exception:
            self._hotkey = None
            QShortcut(QKeySequence("F8"), self.w, activated=self.toggle)  # works while SnapDoc has focus

    def shutdown(self) -> None:
        self.stop()
        if self._hotkey:
            try:
                self._hotkey.stop()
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
        self.status.emit("Recording: click through your flow. Press F8 to stop.")

    def stop(self) -> None:
        if not self.recording:
            return
        self.recording = False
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

    def _on_click(self, x: int, y: int) -> None:
        if self.recording and self.filter.accept(x, y, time.monotonic()):
            QTimer.singleShot(recorder.SETTLE_MS, lambda: self._grab(x, y))

    def _grab(self, x: int, y: int) -> None:
        if not self.recording:
            return
        mon = recorder.monitor_for_point((x, y), capture.list_monitors())
        if mon is None:
            return
        try:
            img = capture.grab(mon.index)
        except capture.CaptureError as e:
            self.status.emit(str(e))
            return
        info = window_info.active_window()
        self.add_step(img, (x, y), mon, info.title if info else "")

    def add_step(self, img, point: tuple[int, int], mon: MonitorInfo, title: str) -> None:
        """Store the grabbed screen as a new step with a marker where the click was."""
        pos = recorder.marker_position(point, mon, img.size)
        if pos is None:
            return
        w = self.w
        try:
            step = w.doc.add_image(img, recorder.click_caption(title))
        except OSError as e:
            self.status.emit(f"Couldn't save the screenshot: {e}")
            return
        w.doc.add_annotation(step.id, ClickMarker(pos[0], pos[1]))
        w.step_flow.refresh(step.id)
        w.save_session()
        self.count += 1
        self._update_indicator()
