"""Annotations drawn on top of a screenshot: boxes, highlights, (later) arrows, text, redaction.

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
