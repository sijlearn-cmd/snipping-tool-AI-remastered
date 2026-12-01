"""Annotations drawn on top of a screenshot: boxes, highlights, ellipses, lines, arrows, clicks.

They are *data*, not pixels: stored in session.json and drawn only when a report
is exported or the preview is shown. The original PNG is never changed, so every
annotation stays editable (non-destructive editing).

Coordinates are in the original screenshot's pixels.

To add a new annotation type (e.g. an arrow):
1. write a dataclass below with a unique `kind` and a `draw(self, layer)` method,
2. decorate it with `@ANNOTATIONS.register`,
3. add a test in tests/test_imaging.py. Export and saving pick it up automatically.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar

from PIL import Image, ImageDraw

from snapdoc.imaging.registry import Registry, Serializable, Unknown


class Annotation(Serializable):
    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        """Draw onto a transparent RGBA layer the size of the screenshot."""
        raise NotImplementedError


ANNOTATIONS: Registry[Annotation] = Registry("annotation")


def hex_to_rgba(color: str, opacity: float = 1.0) -> tuple[int, int, int, int]:
    c = color.lstrip("#")
    r, g, b = (int(c[i : i + 2], 16) for i in (0, 2, 4))
    return r, g, b, round(255 * max(0.0, min(1.0, opacity)))


@ANNOTATIONS.register
@dataclass
class Box(Annotation):
    """An outlined rectangle, e.g. around the button that was clicked."""

    kind: ClassVar[str] = "box"
    x: int
    y: int
    w: int
    h: int
    color: str = "#E53935"
    width: int = 4

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        layer.rectangle(
            (self.x, self.y, self.x + self.w, self.y + self.h),
            outline=hex_to_rgba(self.color),
            width=self.width,
        )


@ANNOTATIONS.register
@dataclass
class Highlight(Annotation):
    """A see-through coloured block over text, like a highlighter pen."""

    kind: ClassVar[str] = "highlight"
    x: int
    y: int
    w: int
    h: int
    color: str = "#FFEB3B"
    opacity: float = 0.4

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        layer.rectangle(
            (self.x, self.y, self.x + self.w, self.y + self.h), fill=hex_to_rgba(self.color, self.opacity)
        )


@ANNOTATIONS.register
@dataclass
class Ellipse(Annotation):
    """An outlined oval (a circle when w == h) drawn inside the rectangle x, y, w, h."""

    kind: ClassVar[str] = "ellipse"
    x: int
    y: int
    w: int
    h: int
    color: str = "#E53935"
    width: int = 4

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        layer.ellipse(
            (self.x, self.y, self.x + self.w, self.y + self.h),
            outline=hex_to_rgba(self.color),
            width=self.width,
        )


@ANNOTATIONS.register
@dataclass
class Line(Annotation):
    """A straight line from (x1, y1) to (x2, y2)."""

    kind: ClassVar[str] = "line"
    x1: int
    y1: int
    x2: int
    y2: int
    color: str = "#E53935"
    width: int = 4

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        layer.line((self.x1, self.y1, self.x2, self.y2), fill=hex_to_rgba(self.color), width=self.width)


@ANNOTATIONS.register
@dataclass
class Arrow(Annotation):
    """A line with a filled triangle head at the end point (x2, y2): where the drag ended."""

    kind: ClassVar[str] = "arrow"
    x1: int
    y1: int
    x2: int
    y2: int
    color: str = "#E53935"
    width: int = 4

    def head(self) -> list[tuple[float, float]]:
        """The triangle's three corners: tip, then the two back corners. Sized from `width`."""
        length = max(10.0, self.width * 4.0)
        angle = math.atan2(self.y2 - self.y1, self.x2 - self.x1)
        bx, by = self.x2 - length * math.cos(angle), self.y2 - length * math.sin(angle)
        dx, dy = -math.sin(angle) * length / 2, math.cos(angle) * length / 2
        return [(self.x2, self.y2), (bx + dx, by + dy), (bx - dx, by - dy)]

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        tip, left, right = self.head()
        base = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2)
        rgba = hex_to_rgba(self.color)
        layer.line((self.x1, self.y1, *base), fill=rgba, width=self.width)  # stop at the head: sharp tip
        layer.polygon([tip, left, right], fill=rgba)


@ANNOTATIONS.register
@dataclass
class ClickMarker(Annotation):
    """Where the tester clicked: a ring with a dot in the middle, centred on (x, y)."""

    kind: ClassVar[str] = "click"
    x: int
    y: int
    radius: int = 18
    color: str = "#43A047"

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        r, rgba = self.radius, hex_to_rgba(self.color)
        ring = max(3, r // 5)
        layer.ellipse((self.x - r, self.y - r, self.x + r, self.y + r), outline=rgba, width=ring)
        dot = max(2, r // 4)
        layer.ellipse((self.x - dot, self.y - dot, self.x + dot, self.y + dot), fill=rgba)


def draw_all(img: Image.Image, annotations: list[Annotation | Unknown]) -> Image.Image:
    """Return a copy of img with every annotation drawn on it."""
    known = [a for a in annotations if isinstance(a, Annotation)]
    if not known:
        return img
    layer_img = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer = ImageDraw.Draw(layer_img)
    for a in known:
        a.draw(layer)
    return Image.alpha_composite(img.convert("RGBA"), layer_img).convert("RGB")
