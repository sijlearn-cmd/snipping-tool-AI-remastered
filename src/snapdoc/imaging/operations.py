"""Image operations applied to a screenshot at export time: resize and crop (later: rotate...).

Like annotations, they are stored as data and applied in order to a copy of the
original image, so they can be undone or changed at any time.
They run *after* annotations are drawn, so annotation coordinates always refer
to the original screenshot.

To add an operation: a dataclass with a unique `kind` and `apply(img) -> img`,
decorated with `@OPERATIONS.register`, plus a test.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from PIL import Image

from snapdoc.imaging.registry import Registry, Serializable, Unknown


class Operation(Serializable):
    order: ClassVar[int] = 1  # lower runs first; Crop is 0 so it always runs before Resize

    def apply(self, img: Image.Image) -> Image.Image:
        raise NotImplementedError


OPERATIONS: Registry[Operation] = Registry("operation")


@OPERATIONS.register
@dataclass
class Resize(Operation):
    """Shrink to fit within max_width x max_height, keeping the aspect ratio. Never enlarges."""

    kind: ClassVar[str] = "resize"
    max_width: int | None = None
    max_height: int | None = None

    def apply(self, img: Image.Image) -> Image.Image:
        w, h = img.size
        scale = min(
            1.0,
            (self.max_width / w) if self.max_width else 1.0,
            (self.max_height / h) if self.max_height else 1.0,
        )
        if scale >= 1.0:
            return img
        size = (max(1, round(w * scale)), max(1, round(h * scale)))
        return img.resize(size, Image.Resampling.LANCZOS)  # LANCZOS keeps text sharpest


@OPERATIONS.register
@dataclass
class Crop(Operation):
    """Keep only the rectangle (x, y, w, h), in original-screenshot pixels. Clamped to the image."""

    kind: ClassVar[str] = "crop"
    order: ClassVar[int] = 0
    x: int = 0
    y: int = 0
    w: int = 1
    h: int = 1

    def apply(self, img: Image.Image) -> Image.Image:
        left, top = max(0, min(self.x, img.width - 1)), max(0, min(self.y, img.height - 1))
        right = max(left + 1, min(self.x + self.w, img.width))
        bottom = max(top + 1, min(self.y + self.h, img.height))
        if (left, top, right, bottom) == (0, 0, img.width, img.height):
            return img
        return img.crop((left, top, right, bottom))


def apply_all(img: Image.Image, operations: list[Operation | Unknown]) -> Image.Image:
    known = [op for op in operations if isinstance(op, Operation)]
    for op in sorted(known, key=lambda o: o.order):  # stable: Crop first, then list order
        img = op.apply(img)
    return img
