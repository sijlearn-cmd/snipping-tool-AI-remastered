"""Zoom and pan maths for the preview (no Qt, so it is easy to test).

A Viewport knows how big the screenshot is, how big the view (widget) is, the
zoom (1.0 = 100 %: one screenshot pixel per screen pixel) and the offset: where
the image's top-left corner sits inside the view. Everything else is derived.
"""

from __future__ import annotations

MIN_ZOOM = 0.10  # 10 %
MAX_ZOOM = 8.00  # 800 %
MARGIN = 12  # empty border around the image when it is fitted


def _clamp(v: float, lo: float, hi: float) -> float:
    return min(max(v, lo), hi)


class Viewport:
    def __init__(self, img_w: int, img_h: int, view_w: int, view_h: int):
        self.img_w, self.img_h = max(1, img_w), max(1, img_h)
        self.view_w, self.view_h = max(1, view_w), max(1, view_h)
        self.zoom = 1.0
        self.offset = (0.0, 0.0)
        self.fitted = True  # True while in "Fit" mode: a resize re-fits the image
        self.fit()

    # ---------- modes ----------
    def fit_zoom(self) -> float:
        """The zoom that shows the whole image inside the view, with a small margin.

        Never above 100 %: a small screenshot is shown at its real size, not blown up.
        """
        aw = max(1, self.view_w - 2 * MARGIN) / self.img_w
        ah = max(1, self.view_h - 2 * MARGIN) / self.img_h
        return _clamp(min(aw, ah), MIN_ZOOM, 1.0)

    def fit(self) -> None:
        self.zoom = self.fit_zoom()
        self.fitted = True
        self._clamp_offset()

    def actual(self) -> None:
        """100 %, centred on what is in the middle of the view now."""
        self.zoom_to(1.0, (self.view_w / 2, self.view_h / 2))

    def resize(self, view_w: int, view_h: int) -> None:
        self.view_w, self.view_h = max(1, view_w), max(1, view_h)
        if self.fitted:
            self.fit()
        else:
            self._clamp_offset()

    # ---------- zoom and pan ----------
    def zoom_at(self, factor: float, anchor: tuple[float, float]) -> None:
        """Multiply the zoom by `factor`, keeping the image point under `anchor` still."""
        self.zoom_to(self.zoom * factor, anchor)

    def zoom_to(self, zoom: float, anchor: tuple[float, float]) -> None:
        """Set the zoom exactly (so 100 % is 1.0, not 0.9999...), keeping `anchor` still."""
        ix, iy = self.view_to_image(*anchor)
        self.zoom = _clamp(zoom, MIN_ZOOM, MAX_ZOOM)
        self.fitted = False
        self.offset = (anchor[0] - ix * self.zoom, anchor[1] - iy * self.zoom)
        self._clamp_offset()

    def pan(self, dx: float, dy: float) -> None:
        self.offset = (self.offset[0] + dx, self.offset[1] + dy)
        self._clamp_offset()

    def _clamp_offset(self) -> None:
        """Keep the image in view: centre it on an axis where it is smaller than
        the view; otherwise never leave an empty gap at either edge."""
        out = []
        for off, img, view in (
            (self.offset[0], self.img_w * self.zoom, self.view_w),
            (self.offset[1], self.img_h * self.zoom, self.view_h),
        ):
            if img <= view:
                out.append((view - img) / 2)
            else:
                out.append(_clamp(off, view - img, 0.0))
        self.offset = (out[0], out[1])

    # ---------- coordinates ----------
    def image_rect(self) -> tuple[float, float, float, float]:
        """(x, y, w, h) of the whole image in view coordinates."""
        return (self.offset[0], self.offset[1], self.img_w * self.zoom, self.img_h * self.zoom)

    def view_to_image(self, x: float, y: float) -> tuple[float, float]:
        return ((x - self.offset[0]) / self.zoom, (y - self.offset[1]) / self.zoom)

    def image_to_view(self, x: float, y: float) -> tuple[float, float]:
        return (self.offset[0] + x * self.zoom, self.offset[1] + y * self.zoom)
