"""The capture workflow: hide the window, wait, grab (full screen, region or active window), show it again.

Also owns the global capture hotkeys (saved choice, default F9/F10/Shift+F10/F11). It only *produces* images (the `captured` signal, with the
control that had the keyboard focus, for the caption); what happens to them is the main window's business.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from typing import Any

from PySide6.QtCore import QByteArray, QObject, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from snapdoc import APP_NAME, capture, element_info, hotkey_win, hotkeys, window_info
from snapdoc.geometry import Rect
from snapdoc.gui.region_selector import RegionCapture
from snapdoc.ui_element import ElementInfo

log = logging.getLogger(__name__)

LAST_REGION_KEY = "capture/last_region"  # QSettings key, "x,y,w,h" in desktop pixels
HIDE_DELAY_MS = 350  # time for the window to disappear before the screenshot
CAPTURE_FAILED = "The screen capture failed. Please try again. Details are in the log."
# hotkey action -> capture mode (the recorder owns the "record" action)
ACTION_MODES = {"full": "full", "region": "region", "repeat_region": "repeat", "window": "window"}
_ACTION_LABELS = {
    "full": "full screen",
    "region": "region",
    "repeat_region": "repeat region",
    "window": "window",
}


class _HotkeyBridge(QObject):
    """pynput calls us from another thread; a Qt signal safely hands it to the GUI thread."""

    triggered = Signal(str)


class CaptureFlow(QObject):
    # PIL.Image, the control that had the focus (ElementInfo, or None: button capture, unknown, or not Windows)
    captured = Signal(object, object)
    status = Signal(str)
    starting = Signal()  # a capture was accepted and the screen is about to be grabbed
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
        self._from_hotkey = False
        self._element: ElementInfo | None = None
        self._hk: Any = None
        self._system: Any = None  # Windows RegisterHotKey object (or a test fake)
        self._shortcuts: dict[str, QShortcut] = {}
        self.keys = self._saved_keys()

    def _saved_keys(self) -> dict[str, hotkeys.Hotkey]:
        values = {a: str(self.qs.value(f"hotkeys/{a}", "")) for a in hotkeys.ACTIONS} if self.qs else {}
        return hotkeys.load(values)

    def key_text(self, action: str) -> str:
        """The key now bound to an action, as text ("F10")."""
        return self.keys[action].text

    # ---------- last region ----------
    def last_region(self) -> Rect | None:
        if self.qs is None:
            return None
        return capture.rect_from_text(self.qs.value(LAST_REGION_KEY, ""))

    def repeat_region(self) -> None:
        """Capture the previous region's rectangle again, with no overlay."""
        if self.last_region() is None:
            self.status.emit(
                f"Capture a region first ({self.key_text('region')}), then {self.key_text('repeat_region')} repeats it."
            )
            return
        self.start("repeat")

    # ---------- hotkeys ----------
    def setup_hotkeys(self, global_hotkeys: bool = True, system: Any = None) -> None:
        """Register the saved keys: Windows system hotkeys, else pynput, else window shortcuts.

        `system` lets a test hand in a fake with `register(bindings, on_press)` and `unregister_all()`.
        """
        self._bridge = _HotkeyBridge()
        self._bridge.triggered.connect(lambda action: self.start(ACTION_MODES[action], from_hotkey=True))
        bindings = self._bindings(self.keys)
        if global_hotkeys:
            if system is None and hotkey_win.supported():
                system = hotkey_win.SystemHotkeys()
            if system is not None:
                self._system = system
                failed = system.register(bindings, self._bridge.triggered.emit)
                self._report(failed)
                return
            if self._start_pynput(bindings):
                self._report({})
                return
        # Shortcuts that work while the window has focus.
        for action, key in bindings.items():
            self._shortcuts[action] = QShortcut(
                QKeySequence(key.text), self.window, activated=lambda a=action: self._on_shortcut(a)
            )

    @staticmethod
    def _bindings(keys: Mapping[str, hotkeys.Hotkey]) -> dict[str, hotkeys.Hotkey]:
        return {a: keys[a] for a in ACTION_MODES}

    def _on_shortcut(self, action: str) -> None:
        if action == "repeat_region":
            self.repeat_region()
        else:
            self.start(ACTION_MODES[action])

    def _start_pynput(self, bindings: Mapping[str, hotkeys.Hotkey]) -> bool:
        try:
            from pynput import keyboard

            emit = self._bridge.triggered.emit
            self._hk = keyboard.GlobalHotKeys(
                {hotkeys.to_pynput(k): (lambda a=a: emit(a)) for a, k in bindings.items()}
            )
            self._hk.daemon = True
            self._hk.start()
            return True
        except Exception:
            self._hk = None
            return False

    def _report(self, failed: Mapping[str, str]) -> None:
        names = ", ".join(f"{self.key_text(a)} {_ACTION_LABELS[a]}" for a in ACTION_MODES if a not in failed)
        if names:
            self.status.emit(f"Global hotkeys active: {names} (work even when minimized)")
        if failed:
            self.status.emit("Some keys could not be used: " + "; ".join(failed.values()))

    def apply_hotkeys(self, bindings: Mapping[str, hotkeys.Hotkey]) -> dict[str, str]:
        """Switch to new keys for the capture actions. Returns {action: reason} for refused keys;
        a refused key keeps working on its old key. Other actions in `bindings` are ignored."""
        new = {a: bindings.get(a, self.keys[a]) for a in ACTION_MODES}
        failed: dict[str, str] = {}
        if self._system is not None:
            failed = dict(self._system.register(new, self._bridge.triggered.emit))
            if failed:  # put the refused actions back on their old keys
                new = {a: self.keys[a] if a in failed else k for a, k in new.items()}
                self._system.register(new, self._bridge.triggered.emit)
        elif self._shortcuts:
            for action, key in new.items():
                self._shortcuts[action].setKey(QKeySequence(key.text))
        else:
            self.stop_hotkeys()
            self._start_pynput(new)
        self.keys.update(new)
        if not self._shortcuts:
            self._report(failed)
        return failed

    def stop_hotkeys(self) -> None:
        if self._system is not None:
            try:
                self._system.unregister_all()
            except Exception:
                pass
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
        self.starting.emit()  # before HIDE_DELAY_MS, so our own pop-ups are gone by the grab
        self._from_hotkey = from_hotkey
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
        # The window is hidden now, so *any* error must end in _fail, which brings it back.
        try:
            # Read the front window and the focused control *after* SnapDoc hid itself (and before the
            # region overlay appears), so they belong to the app under test. The window gives only the
            # rectangle for window capture; the caption comes from the control. A capture started from
            # SnapDoc's own button has no outside focus, so it is not read (empty caption).
            info = window_info.active_window()
            self._element = element_info.focused_element() if self._from_hotkey else None
            if mode == "region":
                self.region = RegionCapture(self)
                self.region.selected.connect(self._on_region)
                self.region.cancelled.connect(self._finish)
                self.region.start()
                return  # _on_region or _finish runs when the tester is done
            img = self._grab_image(mode, info)
        except Exception as e:
            self._fail(e)
            return
        # Outside the try: a problem in whoever receives the image is not a failed capture.
        self._finish()
        self.captured.emit(img, self._element)

    def _grab_image(self, mode: str, info: window_info.WindowInfo | None):
        if mode == "repeat":
            rect = self.last_region()
            if rect is None:
                raise capture.CaptureError(
                    f"No region has been captured yet. Press {self.key_text('region')} first."
                )
            return capture.grab_rect(rect)  # clamps to the current screens
        if mode == "window":
            return self._grab_window(info)
        return capture.grab(self.monitor())

    def _fail(self, error: Exception) -> None:
        log.error("Screen capture failed", exc_info=error)
        # A region capture that failed half-way may already have overlays on screen.
        for overlay in getattr(self.region, "overlays", []):
            overlay.close()
            overlay.deleteLater()
        self._finish(failed=True)
        # CaptureError texts are written for the tester; anything else stays in the log.
        message = str(error) if isinstance(error, capture.CaptureError) else CAPTURE_FAILED
        QMessageBox.critical(self.window, APP_NAME, message)

    def _grab_window(self, info: window_info.WindowInfo | None):
        if info is None:
            self.status.emit("Active-window capture isn't available here, so the full screen was captured.")
            return capture.grab(self.monitor())
        return capture.grab_rect(info.rect)

    def _on_region(self, crop, rect: Rect) -> None:
        if self.qs is not None:
            try:
                self.qs.setValue(LAST_REGION_KEY, capture.rect_to_text(rect))
                self.region_remembered.emit()
            except Exception:  # only "Repeat region" is affected, so keep the screenshot
                log.exception("Could not remember the region")
        self._finish()
        self.captured.emit(crop, self._element)

    def _finish(self, failed: bool = False) -> None:
        self.busy = False
        self.region = None
        if self._restore_after:
            self.window.restoreGeometry(self._saved_geometry)  # also keeps it on a connected screen
            self.window.setWindowState(self._saved_state & ~Qt.WindowState.WindowMinimized)
            self.window.show()  # not showNormal(): that un-maximizes / un-snaps on Windows
            self.window.raise_()
            self.window.activateWindow()
        elif failed:  # a minimized window comes back too, so the error message can be seen
            self.window.setWindowState(self.window.windowState() & ~Qt.WindowState.WindowMinimized)
            self.window.show()
            self.window.raise_()
            self.window.activateWindow()
        else:
            QApplication.beep()
