"""Editing tools for the preview: turn a mouse drag into an annotation.

A tool receives points already converted to *screenshot pixels* (the preview does
the conversion), and returns an Annotation when the drag ends. To add a tool:
1. make the annotation type in snapdoc/imaging/annotations.py,
2. add a Tool here (RectTool covers anything defined by a rectangle),
3. append it to TOOLS. The step editor shows a button for every tool in TOOLS.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from snapdoc.geometry import Rect
from snapdoc.imaging.annotations import Annotation, Box, Highlight

MIN_DRAG_PX = 4  # smaller drags are treated as accidental clicks


@dataclass
class RectTool:
    id: str
    label: str
    tip: str
    make: Callable[[Rect], Annotation]
    _start: tuple[float, float] | None = field(default=None, init=False)
    _end: tuple[float, float] | None = field(default=None, init=False)

    def press(self, x: float, y: float) -> None:
        self._start = self._end = (x, y)

    def move(self, x: float, y: float) -> None:
        if self._start:
            self._end = (x, y)

    def current_rect(self) -> Rect | None:
        """The rectangle being dragged (for drawing a live outline), in screenshot pixels."""
        if not (self._start and self._end):
            return None
        return Rect.from_points(*self._start, *self._end)

    def release(self, x: float, y: float) -> Annotation | None:
        self.move(x, y)
        r = self.current_rect()
        self._start = self._end = None
        if r is None or r.w < MIN_DRAG_PX or r.h < MIN_DRAG_PX:
            return None
        return self.make(r)


def default_tools() -> list[RectTool]:
    """A fresh set of tools (tools keep drag state, so each editor gets its own)."""
    return [
        RectTool(
            "highlight",
            "Highlight",
            "Drag over text to highlight it",
            lambda r: Highlight(r.x, r.y, r.w, r.h),
        ),
        RectTool("box", "Box", "Drag to draw a red box around something", lambda r: Box(r.x, r.y, r.w, r.h)),
    ]
