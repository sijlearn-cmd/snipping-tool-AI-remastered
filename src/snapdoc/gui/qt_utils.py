"""Small conversions between Pillow images and Qt images."""

from __future__ import annotations

import io

from PIL import Image
from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QImage, QPixmap


def pil_to_pixmap(img: Image.Image) -> QPixmap:
    # BMP is uncompressed, so it's fast for big screenshots; PNG keeps transparency (icons).
    fmt = "PNG" if img.mode == "RGBA" else "BMP"
    buf = io.BytesIO()
    img.save(buf, fmt)
    pm = QPixmap()
    pm.loadFromData(buf.getvalue(), fmt)
    return pm


def qimage_to_pil(qimg: QImage) -> Image.Image:
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    qimg.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGB")
