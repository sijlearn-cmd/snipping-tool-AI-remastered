"""Simple monochrome toolbar icons, drawn with QPainter and tinted from the theme.

Each icon is a tiny function that draws on a 64x64 canvas using the current pen colour. Nothing
is stored as an image file: `icon(name, colour)` paints it fresh, so changing theme only means
asking for the icons again with the theme's text colour.

Style (docs/UI_SPEC.md section 5): Fluent-like outline icons designed on a 20 x 20 grid with a
2 px margin (`PAD`), scaled by 3.2 onto the canvas, drawn with a `STROKE` px round pen. Write
coordinates in grid units through the helpers (`g`, `line`, `poly`, `box`, `circle`, `dot`).
To add an icon: write a `_draw_x` function, add it to `_DRAWERS`, then use the name as
`ActionSpec.icon`. Mark-up tool glyphs live in `tool_icons.py` and use the same helpers.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap

SIZE = 64
GRID = 20  # design grid in px; the live area is GRID - 2 * PAD
PAD = 2
SCALE = SIZE / GRID  # 3.2
STROKE = 5  # 1.5 px on the 20 px grid
Draw = Callable[[QPainter], None]


def g(x: float, y: float) -> QPointF:
    """A grid point (20 px design grid) as a canvas point (64 px)."""
    return QPointF(x * SCALE, y * SCALE)


def line(p: QPainter, x1: float, y1: float, x2: float, y2: float) -> None:
    p.drawLine(g(x1, y1), g(x2, y2))


def poly(p: QPainter, *pts: tuple[float, float], close: bool = False) -> None:
    path = QPainterPath(g(*pts[0]))
    for pt in pts[1:]:
        path.lineTo(g(*pt))
    if close:
        path.closeSubpath()
    p.drawPath(path)


def box(p: QPainter, x: float, y: float, w: float, h: float, r: float = 2) -> None:
    p.drawRoundedRect(QRectF(g(x, y), g(x + w, y + h)), r * SCALE, r * SCALE)


def circle(p: QPainter, cx: float, cy: float, r: float) -> None:
    p.drawEllipse(g(cx, cy), r * SCALE, r * SCALE)


def dot(p: QPainter, cx: float, cy: float, r: float = 1.4) -> None:
    """A filled dot in the pen colour."""
    p.save()
    p.setBrush(p.pen().color())
    circle(p, cx, cy, r)
    p.restore()


def _corners(p: QPainter, arm: float = 4) -> None:  # four corner marks = "a region"
    lo, hi = PAD, GRID - PAD
    for x, dx in ((lo, arm), (hi, -arm)):
        for y, dy in ((lo, arm), (hi, -arm)):
            poly(p, (x + dx, y), (x, y), (x, y + dy))


def _capture_full(p: QPainter) -> None:
    box(p, 2, 3, 16, 11)
    line(p, 7, 17, 13, 17)
    line(p, 10, 14, 10, 17)


def _capture_region(p: QPainter) -> None:
    _corners(p)
    circle(p, 10, 10, 2)


def _capture_window(p: QPainter) -> None:
    box(p, 2, 3, 16, 14)
    line(p, 2, 7.5, 18, 7.5)
    dot(p, 5, 5.2, 0.5)


def _repeat(p: QPainter) -> None:  # region corners + a circular arrow
    _corners(p, arm=3.5)
    p.drawArc(QRectF(g(6.5, 6.5), g(13.5, 13.5)), 50 * 16, 260 * 16)
    poly(p, (12.5, 5.2), (13.4, 7.4), (11.2, 8.2))


def _record(p: QPainter) -> None:  # a filled dot in a ring
    circle(p, 10, 10, 7.5)
    dot(p, 10, 10, 3.5)


def _duplicate(p: QPainter) -> None:  # two stacked pages
    box(p, 7, 7, 10.5, 10.5)
    poly(p, (3, 13), (3, 3), (13, 3), (13, 7))


def _replace(p: QPainter) -> None:  # a picture frame and two swap arrows
    box(p, 2, 2, 16, 8)
    line(p, 4, 12.8, 16, 12.8)
    poly(p, (14, 10.9), (16, 12.8), (14, 14.7))
    line(p, 4, 16.2, 16, 16.2)
    poly(p, (5.8, 14.8), (4, 16.2), (5.8, 17.6))


def _auto_fit(p: QPainter) -> None:  # four arrows pointing in
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = 10 + sx * 7.5, 10 + sy * 7.5
            ix, iy = 10 + sx * 2.5, 10 + sy * 2.5
            line(p, cx, cy, ix, iy)
            poly(p, (ix + sx * 3.5, iy), (ix, iy), (ix, iy + sy * 3.5))


def _capture_options(p: QPainter) -> None:  # a stopwatch
    circle(p, 10, 11, 6.5)
    line(p, 10, 11, 10, 7.5)
    line(p, 7.5, 2.5, 12.5, 2.5)
    line(p, 10, 2.5, 10, 4.5)


def _import(p: QPainter) -> None:  # arrow down into a tray
    line(p, 10, 3, 10, 12.5)
    poly(p, (6.5, 9), (10, 12.5), (13.5, 9))
    poly(p, (3, 12), (3, 17), (17, 17), (17, 12))


def _export(p: QPainter) -> None:  # arrow leaving a tray
    line(p, 10, 13, 10, 3.5)
    poly(p, (6.5, 7), (10, 3.5), (13.5, 7))
    poly(p, (3, 11), (3, 17), (17, 17), (17, 11))


def _more(p: QPainter) -> None:  # three dots
    for x in (4, 10, 16):
        dot(p, x, 10, 1.5)


def _curved_arrow(p: QPainter, mirror: bool) -> None:  # undo / redo
    def x(v: float) -> float:
        return GRID - v if mirror else v

    path = QPainterPath(g(x(4), 7))
    path.lineTo(g(x(11), 7))
    path.cubicTo(g(x(18), 7), g(x(18), 16), g(x(11), 16))
    path.lineTo(g(x(7), 16))
    p.drawPath(path)
    poly(p, (x(7.5), 3), (x(4), 7), (x(7.5), 11))


def _clear_marks(p: QPainter) -> None:  # an eraser
    poly(p, (3, 12), (10.5, 4), (16.5, 9.5), (9, 17.5), close=True)
    line(p, 6.8, 8, 12.8, 13.5)
    line(p, 9, 17.5, 17, 17.5)


def _reset_crop(p: QPainter) -> None:  # crop marks with a cross-out line
    poly(p, (6, 2), (6, 14), (18, 14))
    poly(p, (2, 6), (14, 6), (14, 18))
    line(p, 4, 18, 18, 4)


def _up(p: QPainter) -> None:
    line(p, 10, 17, 10, 3.5)
    poly(p, (5.5, 8), (10, 3.5), (14.5, 8))


def _down(p: QPainter) -> None:
    line(p, 10, 3, 10, 16.5)
    poly(p, (5.5, 12), (10, 16.5), (14.5, 12))


def _delete(p: QPainter) -> None:  # a bin
    line(p, 3.5, 5, 16.5, 5)
    poly(p, (7.5, 5), (7.5, 2.5), (12.5, 2.5), (12.5, 5))
    poly(p, (5, 5), (6, 17.5), (14, 17.5), (15, 5))
    line(p, 8.5, 8, 8.5, 14.5)
    line(p, 11.5, 8, 11.5, 14.5)


def _watermark(p: QPainter) -> None:  # a drop shape: the classic "watermark" glyph
    path = QPainterPath(g(10, 2.5))
    path.cubicTo(g(15, 8), g(16.5, 10), g(16.5, 12.2))
    path.cubicTo(g(16.5, 15.4), g(13.6, 17.5), g(10, 17.5))
    path.cubicTo(g(6.4, 17.5), g(3.5, 15.4), g(3.5, 12.2))
    path.cubicTo(g(3.5, 10), g(5, 8), g(10, 2.5))
    p.drawPath(path)


def _page(p: QPainter) -> None:  # the page outline shared by the file-type icons
    poly(p, (5, 17.5), (5, 2.5), (11.5, 2.5), (15.5, 6.5), (15.5, 17.5), close=True)
    poly(p, (11.5, 2.5), (11.5, 6.5), (15.5, 6.5))


def _word(p: QPainter) -> None:  # page with a W
    _page(p)
    poly(p, (6.8, 9.5), (8.4, 15), (10.2, 11), (12, 15), (13.6, 9.5))


def _pdf(p: QPainter) -> None:  # page with text lines
    _page(p)
    for y in (10, 12.5, 15):
        line(p, 7.5, y, 13, y)


def _html(p: QPainter) -> None:  # angle brackets
    poly(p, (7, 5), (2.5, 10), (7, 15))
    poly(p, (13, 5), (17.5, 10), (13, 15))


def _markdown(p: QPainter) -> None:  # a hash sign
    line(p, 7.5, 3, 6.5, 17)
    line(p, 13.5, 3, 12.5, 17)
    line(p, 3.5, 7.5, 16.5, 7.5)
    line(p, 3.5, 12.5, 16.5, 12.5)


def _json(p: QPainter) -> None:  # a pair of curly braces
    for sign, x in ((1, 7.5), (-1, 12.5)):  # left brace opens right, right brace mirrors it
        tip, edge = x - 2.5 * sign, x + 1.5 * sign
        poly(p, (edge, 3), (x, 4.5), (x, 8.5), (tip, 10), (x, 11.5), (x, 15.5), (edge, 17))


def _new(p: QPainter) -> None:
    box(p, 3, 3, 14, 14)
    line(p, 10, 6.5, 10, 13.5)
    line(p, 6.5, 10, 13.5, 10)


def _open(p: QPainter) -> None:  # a folder
    poly(p, (2.5, 15.5), (2.5, 4.5), (8, 4.5), (10, 7), (17.5, 7), (17.5, 15.5), close=True)


def _theme(p: QPainter) -> None:  # a circle, half filled = light/dark
    circle(p, 10, 10, 7.5)
    p.setBrush(p.pen().color())
    p.drawPie(QRectF(g(2.5, 2.5), g(17.5, 17.5)), 90 * 16, 180 * 16)


def _mini(p: QPainter) -> None:  # a window with a small bar docked at its corner
    box(p, 2.5, 3.5, 15, 13)
    box(p, 9, 10, 8.5, 6.5, r=1)


_DRAWERS: dict[str, Draw] = {
    "capture-full": _capture_full,
    "capture-region": _capture_region,
    "capture-window": _capture_window,
    "import": _import,
    "up": _up,
    "down": _down,
    "delete": _delete,
    "watermark": _watermark,
    "word": _word,
    "pdf": _pdf,
    "html": _html,
    "json": _json,
    "markdown": _markdown,
    "new": _new,
    "open": _open,
    "theme": _theme,
    "repeat": _repeat,
    "record": _record,
    "duplicate": _duplicate,
    "replace": _replace,
    "auto-fit": _auto_fit,
    "capture-options": _capture_options,
    "export": _export,
    "more": _more,
    "mini": _mini,
    "undo": lambda p: _curved_arrow(p, mirror=False),
    "redo": lambda p: _curved_arrow(p, mirror=True),
    "clear-marks": _clear_marks,
    "reset-crop": _reset_crop,
}
NAMES = tuple(_DRAWERS)


def icon(name: str, color: str) -> QIcon:
    """A monochrome icon in `color` (e.g. '#1f2328'). Unknown names give an empty icon."""
    from snapdoc.gui import tool_icons  # late import: tool_icons uses the helpers above

    draw = _DRAWERS.get(name) or tool_icons.DRAWERS.get(name)
    if draw is None:
        return QIcon()
    pix = QPixmap(SIZE, SIZE)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), STROKE)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    draw(p)
    p.end()
    return QIcon(pix)
