"""Screen capture helpers. Captures at native (physical) pixel resolution,
so screenshots stay sharp on high-DPI / Retina displays.

No Qt here. The GUI decides *what* to capture; this module only grabs pixels
and explains clearly when the operating system won't allow it.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Callable, Mapping

from PIL import Image

from snapdoc.geometry import MonitorInfo, Rect

try:
    import mss  # fast, multi-monitor, DPI-aware
except ImportError:  # pragma: no cover
    mss = None  # type: ignore[assignment]


class CaptureError(Exception):
    """Screen capture is not possible; the message tells the user how to fix it."""


MAC_PERMISSION_MSG = (
    "SnapDoc isn't allowed to record the screen.\n\n"
    "Open System Settings → Privacy & Security → Screen Recording, turn it on for the "
    "app that runs SnapDoc (Terminal, iTerm or Python), then quit and reopen SnapDoc."
)
WAYLAND_MSG = (
    "This Linux desktop uses Wayland, which blocks apps from taking screenshots directly.\n\n"
    'Log out, pick an "Xorg" / "X11" session on the login screen (e.g. "Ubuntu on Xorg"), '
    "and start SnapDoc again. You can still use Import Images… for screenshots taken elsewhere."
)


def mac_screen_permission() -> bool | None:
    """True/False on macOS 10.15+, None if it can't be checked."""
    try:
        import ctypes
        import ctypes.util

        lib = ctypes.util.find_library("CoreGraphics")
        if not lib:
            return None
        cg = ctypes.cdll.LoadLibrary(lib)
        cg.CGPreflightScreenCaptureAccess.restype = ctypes.c_bool
        if cg.CGPreflightScreenCaptureAccess():
            return True
        # Asks macOS to show its permission prompt / list SnapDoc in Settings.
        cg.CGRequestScreenCaptureAccess.restype = ctypes.c_bool
        cg.CGRequestScreenCaptureAccess()
        return False
    except Exception:
        return None


def check_supported(
    platform: str | None = None,
    env: Mapping[str, str] | None = None,
    mac_permission: Callable[[], bool | None] = mac_screen_permission,
) -> None:
    """Raise CaptureError with a helpful message if capture can't work here.

    The arguments exist so tests can pretend to be another OS.
    """
    platform = platform or sys.platform
    env = os.environ if env is None else env
    if platform.startswith("linux"):
        wayland = env.get("XDG_SESSION_TYPE", "").lower() == "wayland" or bool(env.get("WAYLAND_DISPLAY"))
        if wayland:
            raise CaptureError(WAYLAND_MSG)
        if not env.get("DISPLAY"):
            raise CaptureError(
                "No X11 display found (the DISPLAY variable is empty), so there is no screen to capture."
            )
    elif platform == "darwin":
        if mac_permission() is False:
            raise CaptureError(MAC_PERMISSION_MSG)


def _open_mss():
    """mss 10+ calls it mss.MSS (mss.mss is deprecated); older versions only have mss.mss."""
    return (getattr(mss, "MSS", None) or mss.mss)()


def list_monitors() -> list[MonitorInfo]:
    """Every physical monitor (mss index 1..N). Index 0 means 'all screens combined'."""
    if not mss:
        return []
    with _open_mss() as s:
        return [
            MonitorInfo(i, m["left"], m["top"], m["width"], m["height"])
            for i, m in enumerate(s.monitors)
            if i > 0
        ]


def monitor_count() -> int:
    try:
        return max(1, len(list_monitors()))
    except Exception:
        return 1


def grab(monitor: int = 0) -> Image.Image:
    """monitor=0 -> every screen combined; 1..N -> one specific screen."""
    check_supported()
    try:
        if mss:
            with _open_mss() as s:
                mon = s.monitors[monitor if monitor < len(s.monitors) else 0]
                shot = s.grab(mon)
                return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
        from PIL import ImageGrab

        return ImageGrab.grab(all_screens=(monitor == 0)).convert("RGB")
    except CaptureError:
        raise
    except Exception as e:
        hint = f"\n\n{MAC_PERMISSION_MSG}" if sys.platform == "darwin" else ""
        raise CaptureError(f"Screen capture failed: {e}{hint}") from e


def clamp_rect(rect: Rect, bounds: Rect) -> Rect | None:
    """The part of `rect` that lies inside `bounds`, or None if they don't overlap."""
    left, top = max(rect.x, bounds.x), max(rect.y, bounds.y)
    right = min(rect.x + rect.w, bounds.x + bounds.w)
    bottom = min(rect.y + rect.h, bounds.y + bounds.h)
    if right <= left or bottom <= top:
        return None
    return Rect(left, top, right - left, bottom - top)


def rect_to_text(rect: Rect) -> str:
    """ "x,y,w,h" - how a rectangle is kept in QSettings."""
    return f"{rect.x},{rect.y},{rect.w},{rect.h}"


def rect_from_text(text: object) -> Rect | None:
    """Undo `rect_to_text`; None for anything that isn't four integers with a positive size."""
    try:
        x, y, w, h = (int(p) for p in str(text).split(","))
    except ValueError:
        return None
    return Rect(x, y, w, h) if w > 0 and h > 0 else None


def grab_rect(rect: Rect) -> Image.Image:
    """Capture one rectangle (physical pixels on the virtual desktop), clipped to the screens."""
    check_supported()
    try:
        with _open_mss() as s:
            v = s.monitors[0]  # every screen combined
            box = clamp_rect(rect, Rect(v["left"], v["top"], v["width"], v["height"]))
            if box is None:
                raise CaptureError("That window is off screen, so there is nothing to capture.")
            shot = s.grab({"left": box.x, "top": box.y, "width": box.w, "height": box.h})
            return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
    except CaptureError:
        raise
    except Exception as e:
        raise CaptureError(f"Screen capture failed: {e}") from e
