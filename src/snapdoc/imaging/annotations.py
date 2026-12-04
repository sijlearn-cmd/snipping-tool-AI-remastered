"""Annotations drawn on top of a screenshot: boxes, highlights, ellipses, lines, arrows, clicks.

They are *data*, not pixels: stored in session.json and drawn only when a report
is exported or the preview is shown. The original PNG is never changed, so every
annotation stays editable (non-destructive editing).

Coordinates are in the original screenshot's pixels.

To add a new annotation type (e.g. an arrow):
1. write a dataclass below with a unique `kind` and a `draw(self, layer)` method,
2. decorate it with `@ANNOTATIONS.register`,
3. add a test in tests/test_imaging.py. Export and saving pick it up automatically.

Most annotations only paint on a transparent layer (`draw`). Redaction needs the screenshot's own
pixels, so an annotation may also define `apply(img) -> img`: `draw_all` runs every `apply` first
(on a copy, so the source image is never changed) and then draws the layer on top.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from snapdoc.imaging.registry import Registry, Serializable, Unknown
from snapdoc.imaging.smooth import scaled, supersample_factor


class Annotation(Serializable):
    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        """Draw onto a transparent RGBA layer the size of the screenshot."""
        raise NotImplementedError

    def apply(self, img: Image.Image) -> Image.Image:
        """Optional: change the screenshot's pixels (e.g. redaction). Default: leave it alone."""
        return img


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


FONT_NAMES = ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf")


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """DejaVu Sans or Arial if installed, else Pillow's built-in font (same everywhere we draw text)."""
    for name in FONT_NAMES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


@ANNOTATIONS.register
@dataclass
class Badge(Annotation):
    """A filled circle with a white number, centred on (x, y): "click (1), then (2)"."""

    kind: ClassVar[str] = "badge"
    x: int
    y: int
    number: int
    color: str = "#E53935"
    size: int = 28  # circle diameter in screenshot pixels

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        r = self.size / 2
        layer.ellipse((self.x - r, self.y - r, self.x + r, self.y + r), fill=hex_to_rgba(self.color))
        label = str(self.number)
        font = load_font(round(self.size * (0.6 if len(label) == 1 else 0.45)))
        layer.text((self.x, self.y), label, fill=(255, 255, 255, 255), font=font, anchor="mm")


@ANNOTATIONS.register
@dataclass
class Text(Annotation):
    """A text label with its top-left corner at (x, y), on a semi-opaque white box so it reads anywhere."""

    kind: ClassVar[str] = "text"
    x: int
    y: int
    text: str
    color: str = "#E53935"
    size: int = 20  # font size in screenshot pixels

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        if not self.text.strip():
            return  # empty text draws nothing
        font, pad = load_font(self.size), max(3, self.size // 4)
        left, top, right, bottom = layer.textbbox((self.x + pad, self.y + pad), self.text, font=font)
        layer.rectangle((self.x, self.y, right + pad, bottom + pad), fill=(255, 255, 255, 210))
        layer.text((self.x + pad, self.y + pad), self.text, fill=hex_to_rgba(self.color), font=font)


def next_badge_number(annotations: list[Annotation | Unknown]) -> int:
    """1 for the first badge, then one more than the highest badge number already placed."""
    numbers = [a.number for a in annotations if isinstance(a, Badge)]
    return max(numbers, default=0) + 1


REDACT_MODES = ("pixelate", "blur", "black")
PIXELATE_FACTOR = 12  # the area is shrunk to 1/12 and enlarged again
BLUR_RADIUS = 12


@ANNOTATIONS.register
@dataclass
class Redact(Annotation):
    """Hides sensitive data under the rectangle: 'pixelate', 'blur' or 'black'. Changes pixels, not the PNG file."""

    kind: ClassVar[str] = "redact"
    x: int
    y: int
    w: int
    h: int
    mode: str = "pixelate"

    def draw(self, layer: ImageDraw.ImageDraw) -> None:
        pass  # all the work is in apply(): it needs the screenshot's pixels

    def apply(self, img: Image.Image) -> Image.Image:
        left, top = max(0, self.x), max(0, self.y)
        right, bottom = min(img.width, self.x + self.w), min(img.height, self.y + self.h)
        if right <= left or bottom <= top:
            return img  # entirely outside the image: nothing to hide
        box = (left, top, right, bottom)
        area = img.crop(box)
        if self.mode == "black":
            area = Image.new(img.mode, area.size, (0, 0, 0))
        elif self.mode == "blur":
            area = area.filter(ImageFilter.GaussianBlur(BLUR_RADIUS))
        else:  # pixelate (also the fallback for an unknown mode: never leave data visible)
            small = (max(1, area.width // PIXELATE_FACTOR), max(1, area.height // PIXELATE_FACTOR))
            area = area.resize(small, Image.Resampling.BILINEAR).resize(area.size, Image.Resampling.NEAREST)
        img.paste(area, box)
        return img


def draw_all(img: Image.Image, annotations: list[Annotation | Unknown]) -> Image.Image:
    """Return a copy of img with every annotation applied and drawn on it."""
    known = [a for a in annotations if isinstance(a, Annotation)]
    if not known:
        return img
    base = img.convert("RGB")
    if base is img:
        base = img.copy()
    for a in known:
        base = a.apply(base)  # pixel changes (redaction) first, so marks drawn later stay visible
    k = supersample_factor(img.size)
    layer_img = Image.new("RGBA", (img.width * k, img.height * k), (0, 0, 0, 0))
    layer = ImageDraw.Draw(layer_img)
    for a in known:
        (scaled(a, k) if k > 1 else a).draw(layer)
    if k > 1:  # shrink with premultiplied alpha, so transparent black doesn't darken the edges
        layer_img = layer_img.convert("RGBa").reduce(k).convert("RGBA")
    return Image.alpha_composite(base.convert("RGBA"), layer_img).convert("RGB")
