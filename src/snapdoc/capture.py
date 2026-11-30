"""Screen capture helpers. Captures at native (physical) pixel resolution,
so screenshots stay sharp on high-DPI / Retina displays."""
from __future__ import annotations

from PIL import Image

try:
    import mss  # fast, multi-monitor, DPI-aware
except ImportError:  # pragma: no cover
    mss = None


def monitor_count() -> int:
    if mss:
        with mss.mss() as s:
            return len(s.monitors) - 1
    return 1


def grab(monitor: int = 0) -> Image.Image:
    """monitor=0 -> every screen combined; 1..N -> one specific screen."""
    if mss:
        with mss.mss() as s:
            mon = s.monitors[monitor if monitor < len(s.monitors) else 0]
            shot = s.grab(mon)
            return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
    from PIL import ImageGrab
    return ImageGrab.grab(all_screens=(monitor == 0)).convert("RGB")
