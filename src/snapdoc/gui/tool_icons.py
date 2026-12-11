"""Glyphs for the mark-up tools (select, box, ellipse ...), same style as `icons.py`.

They use the same 20 px grid helpers and the same `Draw` signature; `icons.icon(name, colour)`
looks here after its own table, so callers never import this module directly.
"""

from __future__ import annotations

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter, QPainterPath

from snapdoc.gui.icons import Draw, box, circle, dot, g, line, poly


def _select(p: QPainter) -> None:  # a pointer arrow
    poly(p, (5, 3), (5, 16), (8.3, 12.8), (10.8, 17.2), (13, 16), (10.5, 11.8), (15, 11.2), close=True)


def _box(p: QPainter) -> None:
    box(p, 3, 4.5, 14, 11, 1)


def _ellipse(p: QPainter) -> None:
    p.drawEllipse(QRectF(g(3, 4.5), g(17, 15.5)))


def _line(p: QPainter) -> None:
    line(p, 5, 15, 15, 5)
    dot(p, 4.5, 15.5, 1.3)
    dot(p, 15.5, 4.5, 1.3)


def _arrow(p: QPainter) -> None:
    line(p, 3.5, 16.5, 16, 4)
    poly(p, (8.5, 4), (16, 4), (16, 11.5))


def _highlight(p: QPainter) -> None:  # a marker tip over its stroke
    poly(p, (5.5, 11), (12, 4), (16, 8), (9.5, 14.5), close=True)
    poly(p, (5.5, 11), (4, 15), (9.5, 14.5))
    line(p, 10, 17.5, 17, 17.5)


def _badge(p: QPainter) -> None:  # a circle with a "1"
    circle(p, 10, 10, 7.5)
    poly(p, (8.2, 8), (10.4, 6.3), (10.4, 13.7))


def _text(p: QPainter) -> None:  # a "T"
    line(p, 4, 4.5, 16, 4.5)
    line(p, 10, 4.5, 10, 16)
    line(p, 7.5, 16, 12.5, 16)


def _redact(p: QPainter) -> None:  # an eye with a slash
    path = QPainterPath(g(2, 10))
    path.quadTo(g(10, 2.5), g(18, 10))
    path.quadTo(g(10, 17.5), g(2, 10))
    p.drawPath(path)
    circle(p, 10, 10, 2.4)
    line(p, 3.5, 16.5, 16.5, 3.5)


def _crop(p: QPainter) -> None:  # two overlapping crop marks
    poly(p, (6, 2), (6, 14), (18, 14))
    poly(p, (2, 6), (14, 6), (14, 18))


def _shield(p: QPainter) -> None:  # a shield with a tick: "check this step for sensitive data"
    path = QPainterPath(g(10, 2.5))
    path.lineTo(g(16.5, 5))
    path.lineTo(g(16.5, 10))
    path.quadTo(g(16.5, 15.5), g(10, 18))
    path.quadTo(g(3.5, 15.5), g(3.5, 10))
    path.lineTo(g(3.5, 5))
    path.closeSubpath()
    p.drawPath(path)
    poly(p, (7, 10), (9.2, 12.3), (13, 7.8))


DRAWERS: dict[str, Draw] = {
    "select": _select,
    "box": _box,
    "ellipse": _ellipse,
    "line": _line,
    "arrow": _arrow,
    "highlight": _highlight,
    "badge": _badge,
    "text": _text,
    "redact": _redact,
    "crop": _crop,
    "shield": _shield,
}
COMMANDS = ("shield",)  # glyphs for commands, not tools (the find-sensitive-data button)
NAMES = tuple(n for n in DRAWERS if n not in COMMANDS)  # the mark-up tools
