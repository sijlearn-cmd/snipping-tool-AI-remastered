"""The SnapDoc app icon, drawn in code (no image files to keep in sync).

A blue rounded square with a white page and a dashed "capture" corner.
Used for the window icon at runtime and turned into SnapDoc.ico for the Windows build.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]


def draw_icon(size: int = 256) -> Image.Image:
    s = size / 256  # draw on a 256 grid, scale to the requested size
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8 * s, 8 * s, 248 * s, 248 * s), radius=48 * s, fill=(47, 128, 237))
    d.rounded_rectangle((64 * s, 44 * s, 192 * s, 212 * s), radius=10 * s, fill="white")
    for i, y in enumerate((84, 112, 140, 168)):  # text lines on the page
        d.rectangle((84 * s, y * s, (172 - 30 * (i % 2)) * s, (y + 10) * s), fill=(190, 205, 230))
    w = max(2, round(10 * s))  # capture corner marks
    for x0, y0, dx, dy in ((40, 28, 1, 1), (216, 228, -1, -1)):
        d.line(((x0 * s, y0 * s), ((x0 + 36 * dx) * s, y0 * s)), fill=(255, 210, 70), width=w)
        d.line(((x0 * s, y0 * s), (x0 * s, (y0 + 36 * dy) * s)), fill=(255, 210, 70), width=w)
    return img


def write_ico(path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    draw_icon(256).save(path, format="ICO", sizes=[(n, n) for n in ICO_SIZES])
    return path
