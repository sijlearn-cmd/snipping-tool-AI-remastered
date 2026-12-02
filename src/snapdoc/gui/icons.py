"""Simple monochrome toolbar icons, drawn with QPainter and tinted from the theme.

Each icon is a tiny function that draws on a 64x64 canvas using the current pen colour. Nothing
is stored as an image file: `icon(name, colour)` paints it fresh, so changing theme only means
asking for the icons again with the theme's text colour. To add an icon: write a `_draw_x`
function, add it to `_DRAWERS`, then use the name as `ActionSpec.icon`.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF

SIZE = 64
Draw = Callable[[QPainter], None]


def _box(p: QPainter, x: float, y: float, w: float, h: float) -> None:
    p.drawRoundedRect(QRectF(x, y, w, h), 5, 5)


def _corners(p: QPainter) -> None:  # four dashed-looking corner marks = "a region"
    for sx, sy in ((10, 10), (54, 10), (10, 54), (54, 54)):
        dx = 12 if sx < 32 else -12
        dy = 12 if sy < 32 else -12
        p.drawPolyline(QPolygonF([QPointF(sx + dx, sy), QPointF(sx, sy), QPointF(sx, sy + dy)]))


def _capture_full(p: QPainter) -> None:
    _box(p, 8, 12, 48, 32)
    p.drawLine(24, 54, 40, 54)
    p.drawLine(32, 44, 32, 54)


def _capture_region(p: QPainter) -> None:
    _corners(p)
    p.drawEllipse(QPointF(32, 32), 4, 4)


def _capture_window(p: QPainter) -> None:
    _box(p, 8, 10, 48, 44)
    p.drawLine(8, 22, 56, 22)
    p.drawPoint(16, 16)


def _import(p: QPainter) -> None:
    p.drawLine(32, 8, 32, 40)
    p.drawPolyline(QPolygonF([QPointF(20, 28), QPointF(32, 40), QPointF(44, 28)]))
    p.drawPolyline(QPolygonF([QPointF(10, 40), QPointF(10, 54), QPointF(54, 54), QPointF(54, 40)]))


def _up(p: QPainter) -> None:
    p.drawLine(32, 52, 32, 12)
    p.drawPolyline(QPolygonF([QPointF(18, 26), QPointF(32, 12), QPointF(46, 26)]))


def _down(p: QPainter) -> None:
    p.drawLine(32, 12, 32, 52)
    p.drawPolyline(QPolygonF([QPointF(18, 38), QPointF(32, 52), QPointF(46, 38)]))


def _delete(p: QPainter) -> None:
    p.drawLine(12, 16, 52, 16)
    p.drawLine(26, 16, 26, 10)
    p.drawLine(26, 10, 38, 10)
    p.drawLine(38, 10, 38, 16)
    p.drawPolyline(QPolygonF([QPointF(16, 16), QPointF(20, 54), QPointF(44, 54), QPointF(48, 16)]))
    p.drawLine(28, 26, 28, 44)
    p.drawLine(36, 26, 36, 44)


def _watermark(p: QPainter) -> None:  # a drop shape: the classic "watermark" glyph
    path = QPolygonF([QPointF(32, 8), QPointF(48, 34), QPointF(32, 56), QPointF(16, 34)])
    p.drawPolygon(path)


def _document(p: QPainter) -> None:  # the page outline shared by the file-type icons
    p.drawPolyline(
        QPolygonF([QPointF(16, 8), QPointF(40, 8), QPointF(50, 18), QPointF(50, 56), QPointF(16, 56)])
    )
    p.drawPolyline(QPolygonF([QPointF(16, 8), QPointF(16, 56)]))
    p.drawPolyline(QPolygonF([QPointF(40, 8), QPointF(40, 18), QPointF(50, 18)]))


def _word(p: QPainter) -> None:  # page with a W
    _document(p)
    p.drawPolyline(
        QPolygonF([QPointF(20, 30), QPointF(25, 48), QPointF(33, 34), QPointF(41, 48), QPointF(46, 30)])
    )


def _pdf(p: QPainter) -> None:  # page with text lines
    _document(p)
    for y in (30, 38, 46):
        p.drawLine(23, y, 43, y)


def _html(p: QPainter) -> None:  # angle brackets
    p.drawPolyline(QPolygonF([QPointF(24, 16), QPointF(8, 32), QPointF(24, 48)]))
    p.drawPolyline(QPolygonF([QPointF(40, 16), QPointF(56, 32), QPointF(40, 48)]))


def _markdown(p: QPainter) -> None:  # a hash sign
    p.drawLine(24, 10, 20, 54)
    p.drawLine(44, 10, 40, 54)
    p.drawLine(10, 24, 54, 24)
    p.drawLine(8, 40, 52, 40)


def _json(p: QPainter) -> None:  # a pair of curly braces
    for sign, x in ((1, 24), (-1, 40)):  # left brace opens right, right brace mirrors it
        tip, edge = x - 8 * sign, x + 4 * sign
        p.drawPolyline(QPolygonF([QPointF(edge, 10), QPointF(x, 14), QPointF(x, 28), QPointF(tip, 32)]))
        p.drawPolyline(QPolygonF([QPointF(tip, 32), QPointF(x, 36), QPointF(x, 50), QPointF(edge, 54)]))


def _new(p: QPainter) -> None:
    _box(p, 10, 10, 44, 44)
    p.drawLine(32, 20, 32, 44)
    p.drawLine(20, 32, 44, 32)


def _open(p: QPainter) -> None:  # a folder
    p.drawPolygon(
        QPolygonF(
            [
                QPointF(8, 14),
                QPointF(26, 14),
                QPointF(32, 22),
                QPointF(56, 22),
                QPointF(56, 52),
                QPointF(8, 52),
            ]
        )
    )


def _theme(p: QPainter) -> None:  # a circle, half filled = light/dark
    p.drawEllipse(QPointF(32, 32), 22, 22)
    p.setBrush(p.pen().color())
    p.drawPie(QRectF(10, 10, 44, 44), 90 * 16, 180 * 16)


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
}
NAMES = tuple(_DRAWERS)


def icon(name: str, color: str) -> QIcon:
    """A monochrome icon in `color` (e.g. '#1f2328'). Unknown names give an empty icon."""
    draw = _DRAWERS.get(name)
    if draw is None:
        return QIcon()
    pix = QPixmap(SIZE, SIZE)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), 4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    draw(p)
    p.end()
    return QIcon(pix)
