"""Which window is in front, and where is it? No Qt here.

Only Windows is supported for now. On other systems `active_window()` returns None
and the caller falls back to a full-screen capture.

Coordinates are *physical* pixels on the virtual desktop (all screens combined),
the same system mss uses for screenshots.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any

from snapdoc.geometry import Rect

DWMWA_EXTENDED_FRAME_BOUNDS = 9  # the visible frame, without Windows 10/11's invisible resize border


@dataclass(frozen=True)
class WindowInfo:
    title: str
    rect: Rect


def active_window(platform: str | None = None) -> WindowInfo | None:
    """The front window's title and rectangle, or None if unknown / unsupported / no window."""
    platform = platform or sys.platform
    if platform != "win32":
        return None
    try:
        return _windows_active_window()
    except Exception:
        return None


def _default_user32() -> Any:  # pragma: no cover - needs a real Windows desktop
    import ctypes

    return ctypes.windll.user32  # type: ignore[attr-defined]


def foreground_handle(platform: str | None = None, user32: Any = None) -> int | None:
    """The front window's handle, or None if unknown / unsupported. `user32` is injectable for tests."""
    platform = platform or sys.platform
    if platform != "win32":
        return None
    try:
        handle = (user32 or _default_user32()).GetForegroundWindow()
        return int(handle) if handle else None
    except Exception:
        return None


def activate(handle: int, platform: str | None = None, user32: Any = None) -> bool:
    """Bring the window with this handle to the front. False if unsupported or Windows refuses."""
    platform = platform or sys.platform
    if platform != "win32":
        return False
    try:
        return bool((user32 or _default_user32()).SetForegroundWindow(handle))
    except Exception:
        return False


def _windows_active_window() -> WindowInfo | None:  # pragma: no cover - needs a real Windows desktop
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None

    box = wintypes.RECT()
    try:
        dwmapi = ctypes.windll.dwmapi  # type: ignore[attr-defined]
        failed = dwmapi.DwmGetWindowAttribute(
            wintypes.HWND(hwnd), DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(box), ctypes.sizeof(box)
        )
    except Exception:
        failed = 1
    if failed and not user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(box)):
        return None

    length = user32.GetWindowTextLengthW(wintypes.HWND(hwnd))
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(wintypes.HWND(hwnd), buf, length + 1)

    rect = Rect(box.left, box.top, box.right - box.left, box.bottom - box.top)
    if rect.w <= 0 or rect.h <= 0:
        return None
    return WindowInfo(buf.value, rect)
