"""Recorder mode rules: which mouse clicks become steps. No Qt here.

The GUI side (`gui/recorder_flow.py`) listens for clicks and does the screen grab. This file
decides *whether* a click counts (debounce, own window), *which monitor* it was on, and what the
caption says. The OS click hook sits behind the small `ClickSource` interface, so tests use a fake.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from typing import Any, Protocol

from snapdoc import captioning
from snapdoc.geometry import MonitorInfo, Rect, screen_to_image
from snapdoc.ui_element import ElementInfo

DEBOUNCE_S = 0.7  # ignore clicks this soon after the last capture
SETTLE_MS = 300  # wait this long after a click so the app can react before the grab
LOOKUP_DEADLINE_MS = (
    900  # the step is added by now even if the control lookup is still running (card: within 1 s)
)
CHECK_RECHECK_S = 0.5  # a check box shows its new state about this long after the click
NOT_SUPPORTED_MSG = "Recording clicks needs Windows for now. Use F9/F10/F11 to capture steps by hand."


class ClickSource(Protocol):
    """Something that reports left-button presses as desktop pixel positions."""

    def start(self, on_click: Callable[[int, int], None]) -> None: ...

    def stop(self) -> None: ...


def is_supported(platform: str | None = None) -> bool:
    """Click recording is only wired up for Windows (like active-window capture)."""
    return (platform or sys.platform) == "win32"


class PynputClickSource:
    """Real mouse hook (pynput). Calls `on_click` from its own thread, so the caller must hop threads."""

    def __init__(self) -> None:
        self._listener: Any = None

    def start(self, on_click: Callable[[int, int], None]) -> None:  # pragma: no cover - needs a desktop
        from pynput import mouse

        def pressed(x: float, y: float, button: object, down: bool) -> None:
            if down and button == mouse.Button.left:
                on_click(round(x), round(y))

        self._listener = mouse.Listener(on_click=pressed)
        self._listener.daemon = True
        self._listener.start()

    def stop(self) -> None:  # pragma: no cover - needs a desktop
        if self._listener is not None:
            self._listener.stop()
            self._listener = None


class ClickFilter:
    """Decides if a click should be captured: not too soon after the last one, not on SnapDoc."""

    def __init__(self, own_rects: Callable[[], list[Rect]] | None = None, debounce_s: float = DEBOUNCE_S):
        self.own_rects = own_rects or (lambda: [])
        self.debounce_s = debounce_s
        self._last: float | None = None

    def reset(self) -> None:
        self._last = None

    def accept(self, x: float, y: float, now: float) -> bool:
        """True (and the debounce clock restarts) if this click should become a step."""
        if self._last is not None and now - self._last < self.debounce_s:
            return False
        if any(r.x <= x < r.x + r.w and r.y <= y < r.y + r.h for r in self.own_rects()):
            return False
        self._last = now
        return True


def monitor_for_point(point: tuple[float, float], monitors: list[MonitorInfo]) -> MonitorInfo | None:
    """The monitor whose area contains the desktop point, or None (e.g. in a gap between screens)."""
    for m in monitors:
        if m.left <= point[0] < m.left + m.width and m.top <= point[1] < m.top + m.height:
            return m
    return None


def marker_position(
    point: tuple[float, float], monitor: MonitorInfo, image_size: tuple[int, int]
) -> tuple[int, int] | None:
    """Where in that monitor's screenshot the click lands (None if it isn't on this monitor)."""
    return screen_to_image(point, Rect(monitor.left, monitor.top, monitor.width, monitor.height), image_size)


def click_caption(el: ElementInfo | None) -> str:
    """The caption for the clicked control, e.g. Click “Add to Cart”. "Click here" when it is unknown."""
    return captioning.click_caption(el)


def caption_source(el: ElementInfo | None) -> dict[str, str] | None:
    """{"kind", "name"} of the control the caption came from, or None (no control, password box, hidden name)."""
    if el is None or el.is_password:
        return None
    name = captioning._usable(el.name)  # same privacy rule as the caption itself
    return {"kind": el.kind, "name": name} if name else None


def look_up_element(
    x: int,
    y: int,
    find: Callable[[int, int], ElementInfo | None],
    started: float,
    sleep: Callable[[float], None] = time.sleep,
    now: Callable[[], float] = time.monotonic,
) -> ElementInfo | None:
    """Find the control at once; for a check box ask again once its new state shows (`started` + 0.5 s)."""
    info = find(x, y)
    if info is not None and info.kind == "check box":
        sleep(max(0.0, started + CHECK_RECHECK_S - now()))
        info = find(x, y) or info
    return info
