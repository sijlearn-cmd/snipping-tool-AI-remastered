"""Smooth (anti-aliased) marks by supersampling (no Qt, no import from `annotations`).

`draw_all` draws every mark on a layer k times bigger, then shrinks the layer back by k.
Shrinking averages each k x k block of pixels, so a diagonal or curved edge gets in-between shades
instead of a staircase. A whole-pixel horizontal/vertical edge stays exactly as sharp as before.
"""

from __future__ import annotations

import dataclasses
from typing import Any

SUPERSAMPLE = 4  # preferred enlargement; lowered for big screenshots
MAX_LAYER_PIXELS = 40_000_000  # budget for the enlarged layer (about 160 MB as RGBA); 1080p x4 fits
# Fields that are positions or sizes in screenshot pixels. Anything else numeric (number, opacity) is not.
GEOMETRY_FIELDS = ("x", "y", "w", "h", "x1", "y1", "x2", "y2", "width", "radius", "size")
POINT_FIELDS = ("points",)  # lists of (x, y) pixel pairs, scaled like positions


def supersample_factor(size: tuple[int, int], budget: int = MAX_LAYER_PIXELS) -> int:
    """The largest of SUPERSAMPLE..2 whose enlarged layer fits the pixel budget, else 1."""
    for k in range(SUPERSAMPLE, 1, -1):
        if size[0] * size[1] * k * k <= budget:
            return k
    return 1


def scaled(mark: Any, k: int) -> Any:
    """A copy of the mark with every geometry field multiplied by k.

    Pillow draws rectangles up to and including pixel x + w, so the last pixel is a whole block
    wide: w and h become (w + 1) * k - 1, which keeps a Box or Highlight exactly as crisp as before.
    """
    names = {f.name for f in dataclasses.fields(mark)}
    new = {}
    for n in GEOMETRY_FIELDS:
        if n in names:
            v = getattr(mark, n)
            new[n] = (v + 1) * k - 1 if n in ("w", "h") else v * k
    for n in POINT_FIELDS:
        if n in names:
            new[n] = [(x * k, y * k) for x, y in getattr(mark, n)]
    return dataclasses.replace(mark, **new)
