"""The big screenshot preview in the middle of the window.

It paints the watermark live (so turning it on is visible before export) and,
when an editing tool is active, turns mouse drags into annotations.
Zoom and pan maths live in `snapdoc.viewport`; this widget only feeds it mouse
and key events: Ctrl+scroll zooms at the cursor, middle-drag (or left-drag with
no tool) pans, double-click toggles Fit / 100 %.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from snapdoc.gui import theme
from snapdoc.gui.tools import LineTool, PenTool, SelectTool, Tool
from snapdoc.imaging.annotations import Marker
from snapdoc.imaging.hit import Mark, bounds
from snapdoc.viewport import Viewport

MARKER_OPACITY = Marker.__dataclass_fields__["opacity"].default  # same see-through level as the saved mark
ZOOM_STEP = 1.25  # one wheel notch or one +/- press


class Preview(QWidget):
    annotationCreated = Signal(object)  # an Annotation, in screenshot pixels
    zoomChanged = Signal(float)  # new zoom, 1.0 = 100 %
    annotationMoved = Signal(int, int, int)  # mark index, dx, dy in screenshot pixels (Select tool)
    annotationDeleted = Signal(int)  # mark index (Select tool + Delete / Backspace)
    overlayClicked = Signal(int)  # index of the proposal outline that was clicked (find sensitive data)

    def __init__(self):
        super().__init__()
        self.pm: QPixmap | None = None
        self.wm: str | None = None
        self.tool: Tool | None = None
        self.vp: Viewport | None = None
        self._pan_from: QPointF | None = None  # last mouse position while panning
        self._marks: list[Mark] = []
        # Proposed redactions: (x, y, w, h, label, selected) in screenshot pixels.
        self.overlay: list[tuple[int, int, int, int, str, bool]] = []
        self.setMinimumSize(320, 240)
        self.setMouseTracking(False)
        self.setFocusPolicy(Qt.StrongFocus)

    def set_pixmap(self, pm, reset: bool = False):
        """Show `pm`. Zoom is kept when the image size is unchanged (e.g. after a new
        mark) unless `reset` is True; a different image starts at Fit."""
        self.pm = pm
        if not pm or pm.isNull():
            self.vp = None
        elif reset or self.vp is None or (self.vp.img_w, self.vp.img_h) != (pm.width(), pm.height()):
            self.vp = Viewport(pm.width(), pm.height(), self.width(), self.height())
        self._zoom_changed()

    # ---------- zoom ----------
    def zoom(self) -> float:
        return self.vp.zoom if self.vp else 1.0

    def _zoom_changed(self) -> None:
        self.update()
        self.zoomChanged.emit(self.zoom())

    def zoom_by(self, factor: float, anchor: QPointF | None = None) -> None:
        if self.vp:
            a = anchor if anchor is not None else QPointF(self.width() / 2, self.height() / 2)
            self.vp.zoom_at(factor, (a.x(), a.y()))
            self._zoom_changed()

    def fit(self) -> None:
        if self.vp:
            self.vp.fit()
            self._zoom_changed()

    def actual_size(self) -> None:
        if self.vp:
            self.vp.actual()
            self._zoom_changed()

    def resizeEvent(self, e):
        if self.vp:
            self.vp.resize(self.width(), self.height())
            self._zoom_changed()
        super().resizeEvent(e)

    def set_watermark(self, text):
        self.wm = text or None
        self.update()

    def set_marks(self, marks: list[Mark]) -> None:
        """Tell the Select tool which marks the current step has (it hit-tests against them)."""
        if isinstance(self.tool, SelectTool):
            self.tool.marks = marks
            if self.tool.selected is not None and self.tool.selected >= len(marks):
                self.tool.selected = None
        self._marks = marks
        self.update()

    def set_overlay(self, items: list[tuple[int, int, int, int, str, bool]]) -> None:
        """Show dashed outlines (x, y, w, h, label, selected) over the screenshot; [] clears them."""
        self.overlay = list(items)
        self.update()

    def set_tool(self, tool: Tool | None) -> None:
        if isinstance(tool, SelectTool):
            tool.marks, tool.selected = self._marks, None
        self.tool = tool
        self.setCursor(Qt.CrossCursor if tool else Qt.ArrowCursor)

    # ---------- coordinates ----------
    def image_rect(self) -> QRect:
        """Where the whole screenshot is drawn in this widget (may be bigger than it when zoomed)."""
        return self._image_rectf().toRect()

    def _image_rectf(self) -> QRectF:
        return QRectF(*self.vp.image_rect()) if self.vp else QRectF()

    def to_image(self, p: QPointF) -> tuple[float, float]:
        """Widget point -> screenshot pixel (clamped to the image)."""
        assert self.vp is not None
        x, y = self.vp.view_to_image(p.x(), p.y())
        return min(max(0.0, x), self.vp.img_w), min(max(0.0, y), self.vp.img_h)

    def to_widget(self, x: float, y: float, w: float, h: float) -> QRect:
        assert self.vp is not None
        x0, y0 = self.vp.image_to_view(x, y)
        x1, y1 = self.vp.image_to_view(x + w, y + h)
        return QRect(round(x0), round(y0), round(x1 - x0), round(y1 - y0))

    # ---------- mouse: pan, or forwarded to the active tool ----------
    def _starts_pan(self, e) -> bool:
        return e.button() == Qt.MiddleButton or (e.button() == Qt.LeftButton and not self.tool)

    def mousePressEvent(self, e):
        if not self.vp:
            return
        if self.overlay and e.button() == Qt.LeftButton:
            x, y = self.to_image(e.position())
            for i in range(len(self.overlay) - 1, -1, -1):  # the last one drawn is on top
                ox, oy, ow, oh = self.overlay[i][:4]
                if ox <= x < ox + ow and oy <= y < oy + oh:
                    self.overlayClicked.emit(i)
                    return
        if self._starts_pan(e):
            self._pan_from = e.position()
            self.setCursor(Qt.ClosedHandCursor)
        elif self.tool and e.button() == Qt.LeftButton:
            x, y = self.to_image(e.position())
            if isinstance(self.tool, PenTool):
                self.tool.press(x, y, straight=bool(e.modifiers() & Qt.ShiftModifier))
            else:
                self.tool.press(x, y)
            self.update()

    def mouseMoveEvent(self, e):
        if self._pan_from is not None and self.vp:
            d = e.position() - self._pan_from
            self._pan_from = e.position()
            self.vp.pan(d.x(), d.y())
            self.update()
        elif self.tool and self.vp:
            self.tool.move(*self.to_image(e.position()), snap=bool(e.modifiers() & Qt.ShiftModifier))
            self.update()

    def mouseReleaseEvent(self, e):
        if self._pan_from is not None and self._starts_pan(e):
            self._pan_from = None
            self.setCursor(Qt.CrossCursor if self.tool else Qt.ArrowCursor)
        elif self.tool and self.vp and e.button() == Qt.LeftButton:
            ann = self.tool.release(*self.to_image(e.position()), snap=bool(e.modifiers() & Qt.ShiftModifier))
            self.update()
            if ann is not None:
                self.annotationCreated.emit(ann)
            if isinstance(self.tool, SelectTool) and (move := self.tool.pending_move):
                self.tool.pending_move = None
                self.annotationMoved.emit(*move)

    def keyPressEvent(self, e):
        t = self.tool
        if isinstance(t, SelectTool) and t.selected is not None:
            if e.key() in (Qt.Key_Delete, Qt.Key_Backspace):
                i, t.selected = t.selected, None
                self.annotationDeleted.emit(i)
                self.update()
                return
            if e.key() == Qt.Key_Escape:
                t.deselect()
                self.update()
                return
        super().keyPressEvent(e)

    def mouseDoubleClickEvent(self, e):
        if self.vp and not self.tool:
            self.fit() if not self.vp.fitted else self.actual_size()

    def wheelEvent(self, e):
        if self.vp and e.modifiers() & Qt.ControlModifier:
            steps = e.angleDelta().y() / 120
            if steps:
                self.zoom_by(ZOOM_STEP**steps, e.position())
            e.accept()
        elif self.vp:  # plain wheel scrolls the zoomed image (Shift = sideways)
            d = e.angleDelta()
            dx, dy = (d.y(), 0) if e.modifiers() & Qt.ShiftModifier else (d.x(), d.y())
            self.vp.pan(dx / 2, dy / 2)
            self.update()
            e.accept()

    # ---------- painting ----------
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        tk = theme.current_tokens()  # read at paint time: the theme can change while the window is open
        p.fillRect(self.rect(), QColor(tk["canvas"]))
        if self.is_empty():
            self._paint_empty_state(p, tk)
            return
        r = self.image_rect()
        p.drawPixmap(self._image_rectf(), self.pm, QRectF(self.pm.rect()))
        p.setPen(QColor(tk["border"]))
        p.drawRect(r.adjusted(0, 0, -1, -1))
        if isinstance(self.tool, SelectTool):
            self._paint_selection(p, self.tool, tk)
        elif self.tool:
            self._paint_drag_outline(p, tk)
        if self.overlay:
            self._paint_overlay(p, tk)
        if self.wm:
            p.save()
            p.translate(r.center())
            p.rotate(-45)
            f = p.font()
            f.setBold(True)
            f.setPixelSize(max(18, int(min(r.width(), r.height()) / 4)))
            p.setFont(f)
            p.setPen(QColor(140, 140, 140, 120))
            p.drawText(
                QRect(-r.width(), -r.height() // 2, r.width() * 2, r.height()), Qt.AlignCenter, self.wm
            )
            p.restore()

    def is_empty(self) -> bool:
        """True while there is no screenshot to show (the friendly empty state is painted)."""
        return not self.pm or self.pm.isNull()

    def _paint_empty_state(self, p: QPainter, tk: dict[str, str]) -> None:
        """A large camera icon with the first steps for a new user."""
        grey = QColor(tk["muted"])
        c = self.rect().center()
        cx, cy = c.x(), c.y() - 50
        p.setPen(QPen(grey, 4))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRect(cx - 45, cy - 25, 90, 62), 10, 10)  # camera body
        p.drawRoundedRect(QRect(cx - 20, cy - 38, 40, 13), 4, 4)  # top bump
        p.drawEllipse(QPoint(cx, cy + 6), 18, 18)  # lens
        size, weight = theme.TYPE_SCALE["subtitle"]
        f = p.font()
        f.setPixelSize(size)
        f.setWeight(QFont.Weight(weight))
        p.setFont(f)
        p.setPen(grey)
        p.drawText(QRect(0, cy + 55, self.width(), 30), Qt.AlignHCenter | Qt.AlignTop, "No screenshot yet")
        size, weight = theme.TYPE_SCALE["body"]
        f.setPixelSize(size)
        f.setWeight(QFont.Weight(weight))
        p.setFont(f)
        p.drawText(
            QRect(0, cy + 90, self.width(), 90),
            Qt.AlignHCenter | Qt.AlignTop,
            "Press F9 to capture the full screen, F10 for a region\n\nor Import Images\u2026",
        )

    def _paint_drag_outline(self, p: QPainter, tk: dict[str, str]) -> None:
        """Dashed accent-colour outline of the mark being dragged (rectangle, ellipse or line)."""
        if isinstance(self.tool, PenTool):
            return self._paint_live_stroke(p, self.tool)
        p.setPen(QPen(QColor(tk["accent"]), 2, Qt.DashLine))
        if isinstance(self.tool, LineTool):
            if line := self.tool.current_line():
                assert self.vp is not None
                a, b = self.vp.image_to_view(*line[:2]), self.vp.image_to_view(*line[2:])
                p.drawLine(QPointF(*a), QPointF(*b))
        elif self.tool and (cur := self.tool.current_rect()):
            r = self.to_widget(cur.x, cur.y, cur.w, cur.h)
            p.drawEllipse(r) if self.tool.outline == "ellipse" else p.drawRect(r)

    def _paint_live_stroke(self, p: QPainter, pen: PenTool) -> None:
        """The highlighter stroke while it is dragged: round pen, multiplied into the picture, like the final mark."""
        pts = pen.current_path()
        if not pts or not self.vp:
            return
        view = [QPointF(*self.vp.image_to_view(x + 0.5, y + 0.5)) for x, y in pts]
        width = pen.style.width_for_marker * self.vp.zoom
        colour = QColor(pen.style.highlight_color)
        colour.setAlphaF(MARKER_OPACITY)
        p.save()
        p.setCompositionMode(QPainter.CompositionMode_Multiply)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(colour, width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        path = QPainterPath(view[0])
        if len(view) == 1:
            path.lineTo(view[0])  # a zero-length line with round caps draws the dot
        for pt in view[1:]:
            path.lineTo(pt)
        p.drawPath(path)
        p.restore()

    def _paint_selection(self, p: QPainter, tool: SelectTool, tk: dict[str, str]) -> None:
        """Dashed outline around the selected mark (follows the mouse while it is being dragged)."""
        if tool.selected is None or tool.selected >= len(tool.marks):
            return
        b = bounds(tool.marks[tool.selected])
        if b is None:
            return
        dx, dy = tool.drag_offset()
        pad = 4
        r = self.to_widget(b[0] + dx - pad, b[1] + dy - pad, b[2] + 2 * pad, b[3] + 2 * pad)
        p.setPen(QPen(QColor(tk["accent"]), 2, Qt.DashLine))
        p.drawRect(r)

    def _paint_overlay(self, p: QPainter, tk: dict[str, str]) -> None:
        """Proposed redactions: dashed `warning` outline when selected, faint when dropped, with a label."""
        for x, y, w, h, label, selected in self.overlay:
            colour = QColor(tk["warning"])
            if not selected:
                colour.setAlpha(90)
            r = self.to_widget(x, y, w, h).adjusted(-2, -2, 2, 2)
            p.setPen(QPen(colour, 2, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(r)
            p.setPen(colour)
            p.drawText(r.left(), r.top() - 3, label)
