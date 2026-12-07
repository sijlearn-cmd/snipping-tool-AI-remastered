"""The capture workflow: hide the window, wait, grab (full screen, region or active window), show it again.

Also owns the global F9/F10/F11 hotkeys. It only *produces* images (the `captured` signal, with the
front window's title for the caption); what happens to them is the main window's business.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QByteArray, QObject, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from snapdoc import APP_NAME, capture, window_info
from snapdoc.geometry import Rect
from snapdoc.gui.region_selector import RegionCapture

LAST_REGION_KEY = "capture/last_region"  # QSettings key, "x,y,w,h" in desktop pixels
HIDE_DELAY_MS = 350  # time for the window to disappear before the screenshot


class _HotkeyBridge(QObject):
    """pynput calls us from another thread; a Qt signal safely hands it to the GUI thread."""

    triggered = Signal(str)


class CaptureFlow(QObject):
    captured = Signal(object, str)  # PIL.Image, title of the window in front ("" if unknown)
    status = Signal(str)
    region_remembered = Signal()  # a region exists now, so "Repeat region" can be enabled

    def __init__(
        self,
        window: QMainWindow,
        delay_s: Callable[[], int],
        monitor: Callable[[], int],
        qsettings: QSettings | None = None,
    ):
        super().__init__(window)
        self.qs = qsettings
        self.window = window
        self.delay_s = delay_s
        self.monitor = monitor
        self.busy = False
        self._restore_after = True
        self._saved_geometry = QByteArray()
        self._saved_state = Qt.WindowState.WindowNoState
        self.region: RegionCapture | None = None
        self._title = ""
        self._hk = None

    # ---------- last region ----------
    def last_region(self) -> Rect | None:
        if self.qs is None:
            return None
        return capture.rect_from_text(self.qs.value(LAST_REGION_KEY, ""))

    def repeat_region(self) -> None:
        """Capture the previous region's rectangle again, with no overlay."""
        if self.last_region() is None:
            self.status.emit("Capture a region first (F10), then Shift+F10 repeats it.")
            return
        self.start("repeat")

    # ---------- hotkeys ----------
    def setup_hotkeys(self, global_hotkeys: bool = True) -> None:
        self._bridge = _HotkeyBridge()
        self._bridge.triggered.connect(lambda mode: self.start(mode, from_hotkey=True))
        try:
            if not global_hotkeys:
                raise RuntimeError("global hotkeys disabled")
            from pynput import keyboard

            self._hk = keyboard.GlobalHotKeys(
                {
                    "<f9>": lambda: self._bridge.triggered.emit("full"),
                    "<f10>": lambda: self._bridge.triggered.emit("region"),
                    "<shift>+<f10>": lambda: self._bridge.triggered.emit("repeat"),
                    "<f11>": lambda: self._bridge.triggered.emit("window"),
                }
            )
            self._hk.daemon = True
            self._hk.start()
            self.status.emit(
                "Global hotkeys active: F9 full screen, F10 region, Shift+F10 repeat region, F11 window (work even when minimized)"
            )
        except Exception:
            self._hk = None
            # Fall back to shortcuts that work while the window has focus.
            QShortcut(QKeySequence("F9"), self.window, activated=lambda: self.start("full"))
            QShortcut(QKeySequence("F10"), self.window, activated=lambda: self.start("region"))
            QShortcut(QKeySequence("Shift+F10"), self.window, activated=self.repeat_region)
            QShortcut(QKeySequence("F11"), self.window, activated=lambda: self.start("window"))

    def stop_hotkeys(self) -> None:
        if self._hk:
            try:
                self._hk.stop()
            except Exception:
                pass

    # ---------- capture ----------
    def start(self, mode: str, from_hotkey: bool = False) -> None:
        """mode: "full", "region", "repeat" (the last region again) or "window"."""
        if self.busy:
            return
        try:
            capture.check_supported()  # fail early, before hiding the window
        except capture.CaptureError as e:
            QMessageBox.warning(self.window, APP_NAME, str(e))
            return
        self.busy = True
        stay_hidden = from_hotkey and self.window.isMinimized()
        self._restore_after = not stay_hidden
        if not stay_hidden:
            # Remember where the window is, so _finish can put it back exactly (hide/show alone
            # can't: showNormal() would un-maximize or un-snap it).
            self._saved_geometry = self.window.saveGeometry()
            self._saved_state = self.window.windowState()
            self.window.hide()
        QTimer.singleShot(self.delay_s() * 1000 + HIDE_DELAY_MS, lambda: self._grab(mode))

    def _grab(self, mode: str) -> None:
        # Read the front window *after* SnapDoc hid itself (and before the region overlay
        # appears), so it is the app under test. None off Windows or if there's no window.
        info = window_info.active_window()
        self._title = info.title if info else ""
        try:
            if mode == "full":
                img = capture.grab(self.monitor())
                self._finish()
                self.captured.emit(img, self._title)
            elif mode == "repeat":
                rect = self.last_region()
                if rect is None:
                    raise capture.CaptureError("No region has been captured yet. Press F10 first.")
                img = capture.grab_rect(rect)  # clamps to the current screens
                self._finish()
                self.captured.emit(img, self._title)
            elif mode == "window":
                img = self._grab_window(info)
                self._finish()
                self.captured.emit(img, self._title)
            else:
                self.region = RegionCapture(self)
                self.region.selected.connect(self._on_region)
                self.region.cancelled.connect(self._finish)
                self.region.start()
        except capture.CaptureError as e:
            self._finish()
            QMessageBox.critical(self.window, APP_NAME, str(e))

    def _grab_window(self, info: window_info.WindowInfo | None):
        if info is None:
            self.status.emit("Active-window capture isn't available here, so the full screen was captured.")
            return capture.grab(self.monitor())
        return capture.grab_rect(info.rect)

    def _on_region(self, crop, rect: Rect) -> None:
        if self.qs is not None:
            self.qs.setValue(LAST_REGION_KEY, capture.rect_to_text(rect))
            self.region_remembered.emit()
        self._finish()
        self.captured.emit(crop, self._title)

    def _finish(self) -> None:
        self.busy = False
        self.region = None
        if self._restore_after:
            self.window.restoreGeometry(self._saved_geometry)  # also keeps it on a connected screen
            self.window.setWindowState(self._saved_state & ~Qt.WindowState.WindowMinimized)
            self.window.show()  # not showNormal(): that un-maximizes / un-snaps on Windows
            self.window.raise_()
            self.window.activateWindow()
        else:
            QApplication.beep()
