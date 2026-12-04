"""Region capture: freeze every screen, let the user drag a rectangle, return the crop.

Why one overlay per screen? Monitors can use different scaling (e.g. a laptop at
150% next to an external monitor at 100%). One big overlay across all screens
can't map mouse positions to pixels correctly in that case. Each overlay
covers exactly one screen and knows that screen's real pixel size.
The math lives in snapdoc.geometry, so it is unit-tested without a display.
"""

from __future__ import annotations

from PIL import Image
from PySide6.QtCore import QObject, QPoint, QRect, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen, QScreen
from PySide6.QtWidgets import QWidget

from snapdoc import capture
from snapdoc.geometry import Rect, ScreenInfo, logical_to_physical, match_monitors
from snapdoc.gui import theme
from snapdoc.gui.qt_utils import pil_to_pixmap, qimage_to_pil

MIN_SIZE = 5  # logical px; smaller drags are treated as accidental clicks


class RegionSelector(QWidget):
    """Covers one screen with a frozen screenshot of it; the user drags a rectangle."""

    selected = Signal(object, object)  # PIL.Image cropped at native resolution, Rect on the desktop (px)
    cancelled = Signal()

    def __init__(
        self,
        img: Image.Image,
        geometry: QRect,
        show_hint: bool = True,
        origin: tuple[int, int] = (0, 0),
    ):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.img = img
        self.pm = pil_to_pixmap(img)
        self.show_hint = show_hint
        self.screen_origin = origin  # where this screen's top-left pixel sits on the whole desktop
        self.setGeometry(geometry)
        self.setCursor(Qt.CrossCursor)
        self.origin: QPoint | None = None
        self.sel = QRect()

    def image_rect(self, r: QRect) -> Rect:
        """Widget (logical) rectangle -> rectangle in this screen's screenshot pixels."""
        return logical_to_physical(
            Rect(r.x(), r.y(), r.width(), r.height()), (self.width(), self.height()), self.img.size
        )

    def paintEvent(self, _):
        p = QPainter(self)
        p.drawPixmap(self.rect(), self.pm)
        p.fillRect(self.rect(), QColor(0, 0, 0, 110))
        if self.sel.isValid() and not self.sel.isEmpty():
            r = self.sel.normalized()
            src = self.image_rect(r)
            p.drawPixmap(r, self.pm, QRect(src.x, src.y, src.w, src.h))
            p.setPen(QPen(QColor(theme.current_tokens()["accent"]), 2))
            p.drawRect(r)
            label = f"{src.w} × {src.h}"  # real pixel size, not logical
            box = QRect(r.left(), max(0, r.top() - 24), 110, 22)
            p.fillRect(box, QColor(0, 0, 0, 170))
            p.setPen(Qt.white)
            p.drawText(box, Qt.AlignCenter, label)
        elif self.show_hint:
            f = p.font()
            f.setPointSize(16)
            p.setFont(f)
            p.setPen(Qt.white)
            p.drawText(self.rect(), Qt.AlignCenter, "Drag to select an area   ·   Esc to cancel")

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            return self.cancelled.emit()
        self.origin = e.position().toPoint()
        self.sel = QRect()
        self.update()

    def mouseMoveEvent(self, e):
        if self.origin is not None:
            # Keep the selection inside this screen.
            pt = e.position().toPoint()
            pt.setX(min(max(0, pt.x()), self.width()))
            pt.setY(min(max(0, pt.y()), self.height()))
            # Rect.from_points gives width = x2 - x1. QRect(p1, p2) would add 1 pixel
            # because it counts both corner pixels.
            r = Rect.from_points(self.origin.x(), self.origin.y(), pt.x(), pt.y())
            self.sel = QRect(r.x, r.y, r.w, r.h)
            self.update()

    def mouseReleaseEvent(self, e):
        if self.origin is None:
            return
        self.mouseMoveEvent(e)
        r = self.sel.normalized()
        self.origin = None
        if r.width() < MIN_SIZE or r.height() < MIN_SIZE:
            self.sel = QRect()
            self.update()
            return
        box = self.image_rect(r)
        crop = self.img.crop(box.as_box())
        ox, oy = self.screen_origin
        self.selected.emit(crop, Rect(box.x + ox, box.y + oy, box.w, box.h))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.cancelled.emit()


def _screen_info(s: QScreen) -> ScreenInfo:
    g = s.geometry()
    return ScreenInfo(g.x(), g.y(), g.width(), g.height(), s.devicePixelRatio())


def grab_screens(screens: list[QScreen]) -> list[tuple[Image.Image, tuple[int, int]]]:
    """Native-resolution screenshot of each Qt screen, in the same order, with its desktop origin.

    Uses mss (real pixels) and matches its monitors to Qt's screens. If a screen
    can't be matched, Qt's own grab is used for that screen as a fallback.
    """
    try:
        monitors = capture.list_monitors()
    except Exception:
        monitors = []
    by_index = {m.index: m for m in monitors}
    mapping = match_monitors([_screen_info(s) for s in screens], monitors)
    images: list[tuple[Image.Image, tuple[int, int]]] = []
    for screen, mon in zip(screens, mapping, strict=True):
        if mon is not None:
            images.append((capture.grab(mon), (by_index[mon].left, by_index[mon].top)))
        else:
            capture.check_supported()
            g = screen.geometry()
            images.append((qimage_to_pil(screen.grabWindow(0).toImage()), (g.x(), g.y())))
    return images


class RegionCapture(QObject):
    """Shows one RegionSelector per screen and reports the first selection made."""

    selected = Signal(object, object)  # crop, desktop rectangle in pixels
    cancelled = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.overlays: list[RegionSelector] = []
        self._finished = False

    def start(self) -> None:
        """Grab all screens first (so the overlays aren't in the picture), then show overlays.

        Raises capture.CaptureError if the screen can't be captured.
        """
        screens = QGuiApplication.screens()
        images = grab_screens(screens)
        primary = QGuiApplication.primaryScreen()
        for screen, (img, origin) in zip(screens, images, strict=True):
            ov = RegionSelector(img, screen.geometry(), show_hint=(screen is primary), origin=origin)
            ov.selected.connect(self._on_selected)
            ov.cancelled.connect(self._on_cancelled)
            self.overlays.append(ov)
            ov.show()
        if self.overlays:
            self.overlays[0].raise_()
            self.overlays[0].activateWindow()

    def _close_all(self):
        for ov in self.overlays:
            ov.close()
            ov.deleteLater()
        self.overlays = []

    def _on_selected(self, crop, rect):
        if self._finished:
            return
        self._finished = True
        self._close_all()
        self.selected.emit(crop, rect)

    def _on_cancelled(self):
        if self._finished:
            return
        self._finished = True
        self._close_all()
        self.cancelled.emit()
