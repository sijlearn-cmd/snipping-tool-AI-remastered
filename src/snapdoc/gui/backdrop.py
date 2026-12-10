"""Windows 11 Mica backdrop for the main window. Does nothing elsewhere.

Mica is the soft, wallpaper-tinted window background of Windows 11 apps. We ask DWM (the Windows
desktop compositor) for it with `DwmSetWindowAttribute(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_MAINWINDOW)`
(Microsoft's documented API, Windows 11 build 22621+). If Windows says no, nothing changes.
"""

from __future__ import annotations

import sys
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMSBT_MAINWINDOW = 2  # Mica
MIN_BUILD = 22621

# Only the window and toolbar go see-through; panels keep their surface colour so text contrast is unchanged.
MICA_STYLE = "QMainWindow, QToolBar { background: transparent; }"


def mica_supported(platform: str, build: int | None) -> bool:
    return platform == "win32" and build is not None and build >= MIN_BUILD


class _CtypesDwm:  # pragma: no cover - needs a real Windows desktop
    def set_window_attribute(self, hwnd: int, attribute: int, value: int) -> int:
        import ctypes
        from ctypes import wintypes

        val = ctypes.c_int(value)
        return int(
            ctypes.windll.dwmapi.DwmSetWindowAttribute(  # type: ignore[attr-defined]
                wintypes.HWND(hwnd), ctypes.c_uint(attribute), ctypes.byref(val), ctypes.sizeof(val)
            )
        )


def _windows_build() -> int | None:
    getter = getattr(sys, "getwindowsversion", None)
    return int(getter().build) if getter else None


def apply_mica(
    window: QWidget, dwm: Any = None, platform: str | None = None, build: int | None = None
) -> bool:
    """Turn on Mica for `window`. True if Windows accepted it; on any failure the window is left untouched."""
    platform = platform or sys.platform
    build = build if build is not None else _windows_build()
    if not mica_supported(platform, build):
        return False
    try:
        result = (dwm or _CtypesDwm()).set_window_attribute(
            int(window.winId()), DWMWA_SYSTEMBACKDROP_TYPE, DWMSBT_MAINWINDOW
        )
    except Exception:
        return False
    if result != 0:
        return False
    window.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
    window.setStyleSheet((window.styleSheet() + " " + MICA_STYLE).strip())
    return True
