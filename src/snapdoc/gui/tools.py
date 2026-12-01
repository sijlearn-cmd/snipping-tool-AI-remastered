"""Editing tools for the preview: turn a mouse drag into an annotation.

A tool receives points already converted to *screenshot pixels* (the preview does
the conversion), and returns an Annotation when the drag ends. To add a tool:
1. make the annotation type in snapdoc/imaging/annotations.py,
2. add a Tool here (RectTool for anything defined by a rectangle, LineTool for two points),
3. add it to default_tools(). The step editor shows a button for every tool there.
Every tool has press/move/release; move and release take snap=True while Shift is held.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

from snapdoc.geometry import Rect
from snapdoc.imaging.annotations import Annotation, Arrow, Box, Ellipse, Highlight, Line

MIN_DRAG_PX = 4  # smaller drags are treated as accidental clicks


@dataclass
class RectTool:
    id: str
    label: str
    tip: str
    make: Callable[[Rect], Annotation]
    outline: str = "rect"  # live outline shape while dragging: "rect" or "ellipse"
    _start: tuple[float, float] | None = field(default=None, init=False)
    _end: tuple[float, float] | None = field(default=None, init=False)

    def press(self, x: float, y: float) -> None:
        self._start = self._end = (x, y)

    def move(self, x: float, y: float, snap: bool = False) -> None:
        if self._start:
            self._end = (x, y)

    def current_rect(self) -> Rect | None:
        """The rectangle being dragged (for drawing a live outline), in screenshot pixels."""
        if not (self._start and self._end):
            return None
        return Rect.from_points(*self._start, *self._end)

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | None:
        self.move(x, y)
        r = self.current_rect()
        self._start = self._end = None
        if r is None or r.w < MIN_DRAG_PX or r.h < MIN_DRAG_PX:
            return None
        return self.make(r)


def snap_45(x1: float, y1: float, x2: float, y2: float) -> tuple[float, float]:
    """Move (x2, y2) so the line from (x1, y1) is horizontal, vertical or diagonal; length kept."""
    length = math.hypot(x2 - x1, y2 - y1)
    angle = round(math.atan2(y2 - y1, x2 - x1) / (math.pi / 4)) * (math.pi / 4)
    return x1 + length * math.cos(angle), y1 + length * math.sin(angle)


@dataclass
class LineTool:
    """Drag from one point to another (line, arrow). Hold Shift to snap to 45° steps."""

    id: str
    label: str
    tip: str
    make: Callable[[int, int, int, int], Annotation]
    _start: tuple[float, float] | None = field(default=None, init=False)
    _end: tuple[float, float] | None = field(default=None, init=False)

    def press(self, x: float, y: float) -> None:
        self._start = self._end = (x, y)

    def move(self, x: float, y: float, snap: bool = False) -> None:
        if self._start:
            self._end = snap_45(*self._start, x, y) if snap else (x, y)

    def current_line(self) -> tuple[int, int, int, int] | None:
        """The line being dragged (start, end), in screenshot pixels."""
        if not (self._start and self._end):
            return None
        (x1, y1), (x2, y2) = self._start, self._end
        return round(x1), round(y1), round(x2), round(y2)

    def current_rect(self) -> Rect | None:
        return None  # lines have no rectangle outline; the preview asks current_line()

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | None:
        self.move(x, y, snap)
        line = self.current_line()
        self._start = self._end = None
        if line is None or math.hypot(line[2] - line[0], line[3] - line[1]) < MIN_DRAG_PX:
            return None
        return self.make(*line)


Tool = RectTool | LineTool


def default_tools() -> list[Tool]:
    """A fresh set of tools (tools keep drag state, so each editor gets its own)."""
    return [
        RectTool(
            "highlight",
            "Highlight",
            "Drag over text to highlight it",
            lambda r: Highlight(r.x, r.y, r.w, r.h),
        ),
        RectTool("box", "Box", "Drag to draw a red box around something", lambda r: Box(r.x, r.y, r.w, r.h)),
        RectTool(
            "ellipse",
            "Ellipse",
            "Drag to circle something",
            lambda r: Ellipse(r.x, r.y, r.w, r.h),
            outline="ellipse",
        ),
        LineTool("line", "Line", "Drag to draw a line (Shift = straight)", lambda *p: Line(*p)),
        LineTool("arrow", "Arrow", "Drag to point at something (Shift = straight)", lambda *p: Arrow(*p)),
    ]
