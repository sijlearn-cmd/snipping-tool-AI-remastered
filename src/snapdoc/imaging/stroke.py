"""Line simplification for free-form strokes (pure functions, no Qt)."""

from __future__ import annotations

import math

Point = tuple[int, int]


def _distance(p: Point, a: Point, b: Point) -> float:
    """How far p is from the segment a-b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def simplify(points: list[Point], tolerance: float = 1.5) -> list[Point]:
    """Ramer-Douglas-Peucker: drop points that sit within `tolerance` pixels of the line between kept ones.

    Both ends are always kept. A long, nearly straight stroke shrinks to a handful of points.
    """
    n = len(points)
    if n < 3:
        return list(points)
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]  # explicit stack: no recursion limit on long strokes
    while stack:
        lo, hi = stack.pop()
        far, far_d = -1, tolerance
        for i in range(lo + 1, hi):
            d = _distance(points[i], points[lo], points[hi])
            if d > far_d:
                far, far_d = i, d
        if far >= 0:
            keep[far] = True
            stack += [(lo, far), (far, hi)]
    return [p for p, k in zip(points, keep, strict=True) if k]
