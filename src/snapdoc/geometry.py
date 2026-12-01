"""Pure math for region capture. No Qt, no screen access, so it is fully unit-tested.

Two coordinate systems are involved:
- *logical* pixels: what Qt widgets and the mouse use. At 150% Windows scaling,
  a 2560-px-wide monitor is 1707 logical pixels wide.
- *physical* pixels: the real pixels in the screenshot.
Each monitor can have its own scaling, so the conversion is done per monitor.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    w: int
    h: int

    @classmethod
    def from_points(cls, x1: float, y1: float, x2: float, y2: float) -> Rect:
        """Build a rectangle from two corners dragged in any direction."""
        left, right = sorted((x1, x2))
        top, bottom = sorted((y1, y2))
        return cls(round(left), round(top), round(right - left), round(bottom - top))

    def as_box(self) -> tuple[int, int, int, int]:
        """(left, top, right, bottom), the format PIL's Image.crop() wants."""
        return (self.x, self.y, self.x + self.w, self.y + self.h)


def logical_to_physical(sel: Rect, logical_size: tuple[int, int], image_size: tuple[int, int]) -> Rect:
    """Map a selection made on one monitor's overlay to pixels in that monitor's screenshot.

    The scale is measured from the actual image instead of trusting the OS-reported
    scale factor, so it stays correct even when that factor is rounded or wrong.
    The result is clamped to the image so a drag past the edge never crashes the crop.
    """
    lw, lh = max(1, logical_size[0]), max(1, logical_size[1])
    iw, ih = image_size
    sx, sy = iw / lw, ih / lh
    left = min(max(0, round(sel.x * sx)), iw)
    top = min(max(0, round(sel.y * sy)), ih)
    right = min(max(0, round((sel.x + sel.w) * sx)), iw)
    bottom = min(max(0, round((sel.y + sel.h) * sy)), ih)
    return Rect(left, top, right - left, bottom - top)


def screen_to_image(
    point: tuple[float, float], monitor_rect: Rect, image_size: tuple[int, int]
) -> tuple[int, int] | None:
    """Map a click on the desktop to a pixel in that monitor's screenshot.

    `point` and `monitor_rect` use the same desktop coordinates (from the OS or mss), so a
    monitor left of the main one has a negative x. The point is made relative to the
    monitor first, then scaled like a one-pixel selection (DPI handled by
    logical_to_physical). Returns None when the click is not on this monitor.
    """
    rx, ry = point[0] - monitor_rect.x, point[1] - monitor_rect.y
    if not (0 <= rx < monitor_rect.w and 0 <= ry < monitor_rect.h):
        return None
    spot = logical_to_physical(Rect(round(rx), round(ry), 0, 0), (monitor_rect.w, monitor_rect.h), image_size)
    return min(spot.x, image_size[0] - 1), min(spot.y, image_size[1] - 1)


@dataclass(frozen=True)
class ScreenInfo:
    """What Qt tells us about a screen (logical position/size + scale factor)."""

    x: int
    y: int
    w: int
    h: int
    dpr: float  # device pixel ratio, e.g. 1.5 for 150%


@dataclass(frozen=True)
class MonitorInfo:
    """What mss tells us about a monitor (its index and position/size)."""

    index: int
    left: int
    top: int
    width: int
    height: int


def match_monitors(screens: list[ScreenInfo], monitors: list[MonitorInfo]) -> list[int | None]:
    """For each Qt screen, find the mss monitor that shows the same display.

    Operating systems report monitor positions differently (logical on macOS,
    physical on Windows with per-monitor DPI, a mix elsewhere), so each pair is
    scored against both interpretations and the closest one wins.
    Returns one mss index per screen, or None when nothing fits.
    """

    def cost(s: ScreenInfo, m: MonitorInfo) -> float:
        options = []
        for scale in (1.0, s.dpr):
            pos = abs(m.left - s.x * scale) + abs(m.top - s.y * scale)
            options.append(pos)
        # Size: the monitor should be the logical size, or the physical size.
        size = min(
            abs(m.width - s.w) + abs(m.height - s.h), abs(m.width - s.w * s.dpr) + abs(m.height - s.h * s.dpr)
        )
        return min(options) + size

    result: list[int | None] = [None] * len(screens)
    pairs = sorted((cost(s, m), si, m.index) for si, s in enumerate(screens) for m in monitors)
    used_screens: set[int] = set()
    used_monitors: set[int] = set()
    for _c, si, mi in pairs:  # greedy: best pairs first, each used once
        if si in used_screens or mi in used_monitors:
            continue
        result[si] = mi
        used_screens.add(si)
        used_monitors.add(mi)
    return result
