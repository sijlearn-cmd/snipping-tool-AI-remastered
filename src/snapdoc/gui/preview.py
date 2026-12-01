"""The big screenshot preview in the middle of the window.

It paints the watermark live (so turning it on is visible before export) and,
when an editing tool is active, turns mouse drags into annotations.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from snapdoc.gui.tools import RectTool


class Preview(QWidget):
    annotationCreated = Signal(object)  # an Annotation, in screenshot pixels

    def __init__(self):
        super().__init__()
        self.pm: QPixmap | None = None
        self.wm: str | None = None
        self.tool: RectTool | None = None
        self._img_rect = QRect()  # where the screenshot is drawn inside this widget
        self.setMinimumSize(320, 240)
        self.setMouseTracking(False)

    def set_pixmap(self, pm):
        self.pm = pm
        self.update()

    def set_watermark(self, text):
        self.wm = text or None
        self.update()

    def set_tool(self, tool: RectTool | None) -> None:
        self.tool = tool
        self.setCursor(Qt.CrossCursor if tool else Qt.ArrowCursor)

    # ---------- coordinates ----------
    def image_rect(self) -> QRect:
        if not self.pm or self.pm.isNull():
            return QRect()
        size = self.pm.size().scaled(self.size() - QSize(24, 24), Qt.KeepAspectRatio)
        r = QRect(QPoint(0, 0), size)
        r.moveCenter(self.rect().center())
        return r

    def to_image(self, p: QPointF) -> tuple[float, float]:
        """Widget point -> screenshot pixel (clamped to the image)."""
        r = self.image_rect()
        sx = self.pm.width() / max(1, r.width())
        sy = self.pm.height() / max(1, r.height())
        x = min(max(0.0, (p.x() - r.x()) * sx), self.pm.width())
        y = min(max(0.0, (p.y() - r.y()) * sy), self.pm.height())
        return x, y

    def to_widget(self, x: float, y: float, w: float, h: float) -> QRect:
        r = self.image_rect()
        s = r.width() / max(1, self.pm.width())
        return QRect(round(r.x() + x * s), round(r.y() + y * s), round(w * s), round(h * s))

    # ---------- mouse: forwarded to the active tool ----------
    def mousePressEvent(self, e):
        if self.tool and self.pm and e.button() == Qt.LeftButton:
            self.tool.press(*self.to_image(e.position()))
            self.update()

    def mouseMoveEvent(self, e):
        if self.tool and self.pm:
            self.tool.move(*self.to_image(e.position()))
            self.update()

    def mouseReleaseEvent(self, e):
        if self.tool and self.pm and e.button() == Qt.LeftButton:
            ann = self.tool.release(*self.to_image(e.position()))
            self.update()
            if ann is not None:
                self.annotationCreated.emit(ann)

    # ---------- painting ----------
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), QColor("#eef0f3"))
        if not self.pm or self.pm.isNull():
            p.setPen(QColor("#777"))
            p.drawText(
                self.rect(),
                Qt.AlignCenter,
                "Capture a screen to get started\n\nF9 = full screen     F10 = select a region",
            )
            return
        r = self.image_rect()
        p.drawPixmap(r, self.pm)
        p.setPen(QColor("#c8ccd2"))
        p.drawRect(r.adjusted(0, 0, -1, -1))
        if self.tool and (cur := self.tool.current_rect()):
            p.setPen(QPen(QColor("#2f80ed"), 2, Qt.DashLine))
            p.drawRect(self.to_widget(cur.x, cur.y, cur.w, cur.h))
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
