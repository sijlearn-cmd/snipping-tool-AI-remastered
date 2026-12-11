"""Editing tools for the preview: turn a mouse drag into an annotation.

A tool receives points already converted to *screenshot pixels* (the preview does
the conversion), and returns an Annotation when the drag ends. To add a tool:
1. make the annotation type in snapdoc/imaging/annotations.py,
2. add a Tool here (RectTool for anything defined by a rectangle, LineTool for two points),
3. add it to default_tools(). The step editor shows a button for every tool there.
Every tool has press/move/release; move and release take snap=True while Shift is held.
All tools from one default_tools() call share one Style (colour, highlight colour, width), which
the colour bar changes; `make` receives it, so a new mark uses whatever is chosen at that moment.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

from snapdoc.colours import marker_width
from snapdoc.geometry import Rect
from snapdoc.imaging.annotations import (
    Annotation,
    Arrow,
    Badge,
    Box,
    Ellipse,
    Line,
    Marker,
    Redact,
    Text,
)
from snapdoc.imaging.hit import Mark, hit_test
from snapdoc.imaging.operations import Crop, Operation
from snapdoc.imaging.stroke import simplify

MIN_DRAG_PX = 4  # smaller drags are treated as accidental clicks


@dataclass
class Style:
    """What new marks look like. Defaults match the annotation defaults (red, yellow, 4 px)."""

    color: str = "#E53935"  # Box, Ellipse, Line, Arrow
    highlight_color: str = "#FFEB3B"  # Highlight
    width: int = 4  # outline / line width in screenshot pixels

    @property
    def width_for_marker(self) -> int:
        """The highlighter pen's width: the chosen line width, scaled up (Medium 4 -> 18 px)."""
        return marker_width(self.width)


@dataclass
class RectTool:
    id: str
    label: str
    tip: str
    make: Callable[[Rect, Style], Annotation | Operation]
    outline: str = "rect"  # live outline shape while dragging: "rect" or "ellipse"
    style: Style = field(default_factory=Style)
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

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | Operation | None:
        self.move(x, y)
        r = self.current_rect()
        self._start = self._end = None
        if r is None or r.w < MIN_DRAG_PX or r.h < MIN_DRAG_PX:
            return None
        return self.make(r, self.style)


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
    make: Callable[[int, int, int, int, Style], Annotation]
    style: Style = field(default_factory=Style)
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
        return self.make(*line, self.style)


PEN_MIN_STEP_PX = 2  # a move is recorded only when it is at least this far from the last point


@dataclass
class PenTool:
    """Free-form highlighter: drag to paint a stroke; Shift held at press makes it a straight line.

    A click without a drag gives a single point, which draws as a round dot.
    """

    id: str
    label: str
    tip: str
    style: Style = field(default_factory=Style)
    outline: str = "rect"
    _points: list[tuple[float, float]] = field(default_factory=list, init=False)
    _straight: bool = field(default=False, init=False)

    def press(self, x: float, y: float, straight: bool = False) -> None:
        self._points, self._straight = [(x, y)], straight

    def move(self, x: float, y: float, snap: bool = False) -> None:
        if not self._points:
            return
        if self._straight:
            self._points = [self._points[0], snap_45(*self._points[0], x, y)]
        elif math.hypot(x - self._points[-1][0], y - self._points[-1][1]) >= PEN_MIN_STEP_PX:
            self._points.append((x, y))

    def current_path(self) -> list[tuple[float, float]]:
        """The stroke so far, in screenshot pixels (empty when no stroke is being drawn)."""
        return list(self._points)

    def current_rect(self) -> Rect | None:
        """Bounds of the stroke so far, including half the pen width (for the repaint area)."""
        if not self._points:
            return None
        xs, ys = [p[0] for p in self._points], [p[1] for p in self._points]
        pad = self.style.width_for_marker / 2
        return Rect(min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad)

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | None:
        self.move(x, y, snap)
        if not self._points:
            return None
        if not self._straight and len(self._points) > 1 and self._points[-1] != (x, y):
            self._points.append((x, y))  # always end exactly where the pointer was released
        if self._straight and len(self._points) > 1:
            pts = [(round(px), round(py)) for px, py in self._points]
        else:
            pts = simplify([(round(px), round(py)) for px, py in self._points])
        self._points, self._straight = [], False
        return Marker(pts, width=self.style.width_for_marker, color=self.style.highlight_color)


@dataclass
class SelectTool:
    """Click a mark to select it, drag it to move it. The preview deletes it (Delete / Backspace).

    The preview keeps `marks` up to date with the current step's annotations. Moving never
    edits them here: `release` records the shift in `pending_move` and the preview reports it
    (the GUI changes data only through Document).
    """

    id: str = "select"
    label: str = "Select"
    tip: str = "Click a mark to select it, drag to move it, Delete removes it"
    outline: str = "rect"
    tolerance: float = 6  # how close a click must be to an outline, in screenshot pixels
    marks: list[Mark] = field(default_factory=list)
    selected: int | None = None
    pending_move: tuple[int, int, int] | None = None  # (index, dx, dy) from the last release
    _start: tuple[float, float] | None = field(default=None, init=False)
    _end: tuple[float, float] | None = field(default=None, init=False)

    def press(self, x: float, y: float) -> None:
        self._start = self._end = (x, y)
        self.pending_move = None
        self.selected = hit_test(self.marks, x, y, self.tolerance)  # empty space deselects

    def move(self, x: float, y: float, snap: bool = False) -> None:
        if self._start:
            self._end = (x, y)

    def drag_offset(self) -> tuple[int, int]:
        """How far the selected mark has been dragged so far (0, 0 if not dragging one)."""
        if self.selected is None or not (self._start and self._end):
            return 0, 0
        return round(self._end[0] - self._start[0]), round(self._end[1] - self._start[1])

    def current_rect(self) -> Rect | None:
        return None  # the preview draws the selection outline itself

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | None:
        self.move(x, y)
        dx, dy = self.drag_offset()
        if self.selected is not None and math.hypot(dx, dy) >= MIN_DRAG_PX:
            self.pending_move = (self.selected, dx, dy)
        self._start = self._end = None
        return None

    def deselect(self) -> None:
        self.selected = None
        self._start = self._end = None


@dataclass
class TextRequest:
    """Returned by a PointTool that needs typed text: where the click was. The editor asks for the text."""

    tool: PointTool
    x: int
    y: int

    def finish(self, text: str) -> Annotation | None:
        return self.tool.make(self.x, self.y, self.tool.style, text)


@dataclass
class PointTool:
    """One click places a mark (badge, text). With ask_text the click returns a TextRequest instead.

    `make` gets the point, the shared Style and the typed text ("" when ask_text is off); it may
    return None (empty text creates nothing).
    """

    id: str
    label: str
    tip: str
    make: Callable[[int, int, Style, str], Annotation | None]
    ask_text: bool = False
    style: Style = field(default_factory=Style)
    _at: tuple[float, float] | None = field(default=None, init=False)

    def press(self, x: float, y: float) -> None:
        self._at = (x, y)

    def move(self, x: float, y: float, snap: bool = False) -> None:
        pass  # nothing to drag

    def current_rect(self) -> Rect | None:
        return None

    def release(self, x: float, y: float, snap: bool = False) -> Annotation | TextRequest | None:
        if self._at is None:
            return None
        self._at = None
        point = round(x), round(y)
        return TextRequest(self, *point) if self.ask_text else self.make(*point, self.style, "")


Tool = RectTool | LineTool | PenTool | PointTool | SelectTool


def default_tools(style: Style | None = None, next_number: Callable[[], int] | None = None) -> list[Tool]:
    """A fresh set of tools sharing one Style (tools keep drag state, so each editor gets its own)."""
    st = style or Style()
    number = next_number or (lambda: 1)  # the editor passes "next badge number of the current step"
    return [
        PenTool("highlight", "Highlight", "Drag over text to highlight it (Shift = straight line)", style=st),
        RectTool(
            "box",
            "Box",
            "Drag to draw a box around something",
            lambda r, s: Box(r.x, r.y, r.w, r.h, color=s.color, width=s.width),
            style=st,
        ),
        RectTool(
            "ellipse",
            "Ellipse",
            "Drag to circle something",
            lambda r, s: Ellipse(r.x, r.y, r.w, r.h, color=s.color, width=s.width),
            outline="ellipse",
            style=st,
        ),
        RectTool(
            "redact",
            "Redact",
            "Hide sensitive data; the original PNG stays in the session folder, "
            "reports contain only the hidden version.",
            lambda r, s: Redact(r.x, r.y, r.w, r.h),
            style=st,
        ),
        RectTool(
            "crop",
            "Crop",
            "Drag over the part to keep; the original PNG stays untouched (Reset crop undoes it)",
            lambda r, s: Crop(r.x, r.y, r.w, r.h),
            style=st,
        ),
        LineTool(
            "line",
            "Line",
            "Drag to draw a line (Shift = straight)",
            lambda x1, y1, x2, y2, s: Line(x1, y1, x2, y2, color=s.color, width=s.width),
            style=st,
        ),
        LineTool(
            "arrow",
            "Arrow",
            "Drag to point at something (Shift = straight)",
            lambda x1, y1, x2, y2, s: Arrow(x1, y1, x2, y2, color=s.color, width=s.width),
            style=st,
        ),
        SelectTool(),
        PointTool(
            "badge",
            "Badge",
            "Click to place the next numbered badge (1, 2, 3...)",
            lambda x, y, s, _t: Badge(x, y, number(), color=s.color),
            style=st,
        ),
        PointTool(
            "text",
            "Text",
            "Click, type a label, Enter to place it (Esc cancels)",
            lambda x, y, s, t: Text(x, y, t.strip(), color=s.color) if t.strip() else None,
            ask_text=True,
            style=st,
        ),
    ]
