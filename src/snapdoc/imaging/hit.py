"""Pick, measure and move marks (no Qt): which mark is under the mouse, and where it is.

Used by the Select tool. Coordinates are screenshot pixels, like the annotations themselves.
Outline marks (box, ellipse, line, arrow) are hit near their edge; filled marks (highlight,
click marker) anywhere inside. Unknown mark kinds are never hit.
"""

from __future__ import annotations

import dataclasses
import math

from snapdoc.imaging.annotations import (
    Annotation,
    Arrow,
    Box,
    ClickMarker,
    Ellipse,
    Highlight,
    Line,
)
from snapdoc.imaging.registry import Unknown

Mark = Annotation | Unknown


def bounds(a: Mark) -> tuple[int, int, int, int] | None:
    """The mark's bounding rectangle as (x, y, w, h), or None for an unknown kind."""
    if isinstance(a, Box | Highlight | Ellipse):
        return a.x, a.y, a.w, a.h
    if isinstance(a, Line | Arrow):
        x, y = min(a.x1, a.x2), min(a.y1, a.y2)
        return x, y, abs(a.x2 - a.x1), abs(a.y2 - a.y1)
    if isinstance(a, ClickMarker):
        return a.x - a.radius, a.y - a.radius, 2 * a.radius, 2 * a.radius
    return None


def _near_segment(x: float, y: float, x1: float, y1: float, x2: float, y2: float, tol: float) -> bool:
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
    return math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= tol


def _hits(a: Mark, x: float, y: float, tol: float) -> bool:
    if isinstance(a, Highlight):
        return a.x <= x <= a.x + a.w and a.y <= y <= a.y + a.h
    if isinstance(a, Box):
        reach = tol + a.width / 2
        inside = a.x - reach <= x <= a.x + a.w + reach and a.y - reach <= y <= a.y + a.h + reach
        deep = a.x + reach < x < a.x + a.w - reach and a.y + reach < y < a.y + a.h - reach
        return inside and not deep
    if isinstance(a, Ellipse):
        rx, ry = a.w / 2, a.h / 2
        if rx <= 0 or ry <= 0:
            return False
        d = math.hypot((x - a.x - rx) / rx, (y - a.y - ry) / ry)  # 1.0 = exactly on the outline
        reach = (tol + a.width / 2) / min(rx, ry)
        return abs(d - 1.0) <= reach
    if isinstance(a, Line | Arrow):
        return _near_segment(x, y, a.x1, a.y1, a.x2, a.y2, tol + a.width / 2)
    if isinstance(a, ClickMarker):
        return math.hypot(x - a.x, y - a.y) <= a.radius + tol
    return False


def hit_test(annotations: list[Mark], x: float, y: float, tolerance: float = 6) -> int | None:
    """Index of the top-most (last drawn) mark at (x, y), or None."""
    for i in range(len(annotations) - 1, -1, -1):
        if _hits(annotations[i], x, y, tolerance):
            return i
    return None


def moved(a: Annotation, dx: int, dy: int) -> Annotation:
    """A copy of the mark shifted by (dx, dy). A kind without a position is returned unchanged."""
    if isinstance(a, Line | Arrow):
        return dataclasses.replace(a, x1=a.x1 + dx, y1=a.y1 + dy, x2=a.x2 + dx, y2=a.y2 + dy)
    if isinstance(a, Box | Highlight | Ellipse | ClickMarker):
        return dataclasses.replace(a, x=a.x + dx, y=a.y + dy)
    return a
