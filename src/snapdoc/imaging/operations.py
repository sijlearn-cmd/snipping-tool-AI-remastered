"""Image operations applied to a screenshot at export time: resize (later: crop, rotate...).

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


def apply_all(img: Image.Image, operations: list[Operation | Unknown]) -> Image.Image:
    for op in operations:
        if isinstance(op, Operation):
            img = op.apply(img)
    return img
