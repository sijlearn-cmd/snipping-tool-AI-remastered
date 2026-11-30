"""The big screenshot preview in the middle of the window.

It also paints the watermark live, so turning the watermark on is visible
before you export.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QWidget


class Preview(QWidget):
    def __init__(self):
        super().__init__()
        self.pm: QPixmap | None = None
        self.wm: str | None = None
        self.setMinimumSize(320, 240)

    def set_pixmap(self, pm):
        self.pm = pm
        self.update()

    def set_watermark(self, text):
        self.wm = text or None
        self.update()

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
        size = self.pm.size().scaled(self.size() - QSize(24, 24), Qt.KeepAspectRatio)
        r = QRect(QPoint(0, 0), size)
        r.moveCenter(self.rect().center())
        p.drawPixmap(r, self.pm)
        p.setPen(QColor("#c8ccd2"))
        p.drawRect(r.adjusted(0, 0, -1, -1))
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
