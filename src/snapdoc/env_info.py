"""Facts about the machine that produced a report (no Qt, no personal data).

Never includes the host name or user name; only OS, Python, screen sizes and the SnapDoc version.
"""

from __future__ import annotations

import platform
import sys

from snapdoc import __version__


def os_description() -> str:
    """e.g. 'Windows 11 (10.0.22631)' or 'Linux 6.1.0'."""
    system, release = platform.system(), platform.release()
    return " ".join(p for p in (system, release) if p) or "Unknown"


def screen_description() -> str | None:
    """e.g. '2 screens: 1920x1080, 2560x1440'; None if the monitors can't be listed."""
    try:
        from snapdoc import capture

        monitors = capture.list_monitors()
    except Exception:
        return None
    if not monitors:
        return None
    sizes = ", ".join(f"{m.width}x{m.height}" for m in monitors)
    n = len(monitors)
    return f"{n} screen{'s' if n != 1 else ''}: {sizes}"


def env_rows() -> list[tuple[str, str]]:
    """Key/value rows for the report's summary table; a row is left out if it can't be found."""
    py = sys.version_info
    rows = [
        ("Operating system", os_description()),
        ("Screens", screen_description()),
        ("SnapDoc", f"{__version__} (Python {py.major}.{py.minor}.{py.micro})"),
    ]
    return [(k, v) for k, v in rows if v]
