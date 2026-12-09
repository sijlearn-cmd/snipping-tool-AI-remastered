"""Windows system hotkeys through ``RegisterHotKey``. No Qt here.

Windows holds the keys for SnapDoc, so the app under test never sees them, and a key another
app already owns is reported (error 1409). Windows only; on other systems everything is a safe
no-op (see ADR 0005). Win32 calls go through one small ``user32`` object so tests can fake it.
"""

from __future__ import annotations

import sys
import threading
from collections.abc import Callable, Mapping
from typing import Protocol

from snapdoc.hotkeys import Hotkey

MOD_ALT = 0x1
MOD_CONTROL = 0x2
MOD_SHIFT = 0x4
MOD_WIN = 0x8
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
ERROR_HOTKEY_ALREADY_REGISTERED = 1409
VK_F10 = 0x79

_MODS = {"Ctrl": MOD_CONTROL, "Alt": MOD_ALT, "Shift": MOD_SHIFT, "Meta": MOD_WIN}
_VK_NAMED = {
    "Print": 0x2C,
    "Pause": 0x13,
    "Insert": 0x2D,
    "Delete": 0x2E,
    "Home": 0x24,
    "End": 0x23,
    "PgUp": 0x21,
    "PgDown": 0x22,
    "Space": 0x20,
    "Tab": 0x09,
    "Esc": 0x1B,
    "Return": 0x0D,
    "Backspace": 0x08,
}
_START_TIMEOUT = 5.0


class User32Like(Protocol):
    """The few Win32 calls we need. Error codes are plain ints (0 = success)."""

    def thread_id(self) -> int: ...
    def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> int: ...
    def unregister_hotkey(self, hotkey_id: int) -> None: ...
    def get_message(self) -> tuple[int, int] | None:
        """Block for the next message: (message, wParam), or None on WM_QUIT / error."""
        ...

    def post_quit(self, thread_id: int) -> None: ...


def supported(platform: str | None = None) -> bool:
    return (platform or sys.platform) == "win32"


def to_win(hotkey: Hotkey) -> tuple[int, int]:
    """(modifier flags with MOD_NOREPEAT, virtual-key code). Raises ValueError for unknown keys."""
    modifiers = MOD_NOREPEAT
    for name in hotkey.modifiers:
        modifiers |= _MODS[name]
    key = hotkey.key
    if len(key) > 1 and key[0] == "F" and key[1:].isdigit():
        return modifiers, 0x70 + int(key[1:]) - 1
    if key in _VK_NAMED:
        return modifiers, _VK_NAMED[key]
    if len(key) == 1 and key.isascii() and key.isalnum():
        return modifiers, ord(key.upper())
    raise ValueError(f"unknown key {key!r}")


def _label(hotkey: Hotkey) -> str:
    key = "Print Screen" if hotkey.key == "Print" else hotkey.key
    return "+".join((*hotkey.modifiers, key))


def _reason(hotkey: Hotkey, code: int) -> str:
    if code == ERROR_HOTKEY_ALREADY_REGISTERED:
        return f"{_label(hotkey)} is used by another app"
    return f"{_label(hotkey)} could not be registered (Windows error {code})"


class SystemHotkeys:
    """Registers keys on one message-loop thread; ``on_press(action)`` runs on that thread."""

    def __init__(self, user32: User32Like | None = None, platform: str | None = None) -> None:
        self._user32 = user32
        self._platform = platform
        self._thread: threading.Thread | None = None
        self._thread_id = 0

    def register(self, bindings: Mapping[str, Hotkey], on_press: Callable[[str], None]) -> dict[str, str]:
        """Try every key. Returns {action: plain reason} for the ones that failed."""
        if not supported(self._platform):
            return dict.fromkeys(bindings, "not supported here")
        self.unregister_all()
        user32 = self._user32 or _RealUser32()
        failed: dict[str, str] = {}
        ready = threading.Event()
        ids: dict[int, str] = {}

        def loop() -> None:
            self._thread_id = user32.thread_id()
            for number, (action, hotkey) in enumerate(bindings.items(), start=1):
                try:
                    modifiers, vk = to_win(hotkey)
                except ValueError:
                    failed[action] = f"{_label(hotkey)} is not a key Windows can hold"
                    continue
                code = user32.register_hotkey(number, modifiers, vk)
                if code:
                    failed[action] = _reason(hotkey, code)
                else:
                    ids[number] = action
            ready.set()
            try:
                while (message := user32.get_message()) is not None:
                    if message[0] == WM_HOTKEY and message[1] in ids:
                        on_press(ids[message[1]])
            finally:
                for number in ids:
                    user32.unregister_hotkey(number)

        self._user32 = user32
        self._thread = threading.Thread(target=loop, name="snapdoc-hotkeys", daemon=True)
        self._thread.start()
        if not ready.wait(_START_TIMEOUT):
            return dict.fromkeys(bindings, "Windows hotkeys did not start")
        return failed

    def unregister_all(self) -> None:
        """Unregister every key and end the thread. Safe to call twice."""
        thread, self._thread = self._thread, None
        if thread is None or self._user32 is None:
            return
        self._user32.post_quit(self._thread_id)
        thread.join(_START_TIMEOUT)


class _RealUser32:  # pragma: no cover - needs a real Windows desktop
    def __init__(self) -> None:
        import ctypes

        self._ctypes = ctypes
        self._user32 = ctypes.WinDLL("user32", use_last_error=True)  # type: ignore[attr-defined]
        self._kernel32 = ctypes.WinDLL("kernel32")  # type: ignore[attr-defined]

    def thread_id(self) -> int:
        return int(self._kernel32.GetCurrentThreadId())

    def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> int:
        if self._user32.RegisterHotKey(None, hotkey_id, modifiers, vk):
            return 0
        return int(self._ctypes.get_last_error()) or 1  # type: ignore[attr-defined]

    def unregister_hotkey(self, hotkey_id: int) -> None:
        self._user32.UnregisterHotKey(None, hotkey_id)

    def get_message(self) -> tuple[int, int] | None:
        from ctypes import wintypes

        msg = wintypes.MSG()
        if self._user32.GetMessageW(self._ctypes.byref(msg), None, 0, 0) <= 0:
            return None
        return int(msg.message), int(msg.wParam)

    def post_quit(self, thread_id: int) -> None:
        self._user32.PostThreadMessageW(thread_id, WM_QUIT, 0, 0)
