"""Image quality presets: how many pixels and colours a report keeps per screenshot.

Pure Pillow, no Qt. Exporters call `prepare_file`; the GUI calls `estimate_bytes`.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from snapdoc.imaging.operations import Resize


@dataclass(frozen=True)
class Quality:
    id: str
    label: str
    max_size: tuple[int, int] | None  # fit within this box; None = keep the size
    colours: int | None  # palette size; None = keep every colour


_FIT = (1600, 2200)  # ~220 PPI on a Word/A4 page
QUALITIES: dict[str, Quality] = {
    q.id: q
    for q in (
        Quality("original", "Original", None, None),
        Quality("high", "High", _FIT, None),
        Quality("compact", "Full size, compact", None, 256),
        Quality("standard", "Standard (recommended)", _FIT, 256),
    )
}
DEFAULT_QUALITY = "standard"


def _quality(quality_id: str) -> Quality:
    return QUALITIES.get(quality_id) or QUALITIES[DEFAULT_QUALITY]


def shrink_image(img: Image.Image, quality_id: str) -> Image.Image:
    """Return `img` reduced as the choice says. Never enlarges; `original` returns it unchanged."""
    q = _quality(quality_id)
    if q.max_size is None and q.colours is None:
        return img
    if q.max_size:
        img = Resize(*q.max_size).apply(img)
    img = img.convert("RGB")  # transparency is out of scope
    if q.colours:
        # No dithering: it adds noise that PNG compresses badly.
        img = img.quantize(q.colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return img


def prepare_file(path: Path, quality_id: str, workdir: Path) -> Path:
    """Path of the screenshot to put in a report. `original` returns `path` itself; others write a new PNG."""
    path = Path(path)
    if _quality(quality_id).id == "original":
        return path
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    out = workdir / f"{path.stem}-{_quality(quality_id).id}.png"
    with Image.open(path) as img:
        shrink_image(img, quality_id).save(out, format="PNG", optimize=True)
    return out


def estimate_bytes(paths: list[Path], quality_id: str, sample: int = 3) -> int:
    """Rough total size: shrink up to `sample` images in memory and scale by the image count."""
    paths = [Path(p) for p in paths]
    if not paths:
        return 0
    if _quality(quality_id).id == "original":
        return sum(p.stat().st_size for p in paths)
    step = max(1, len(paths) // sample)
    picked = paths[::step][:sample]
    total = 0
    for p in picked:
        buf = io.BytesIO()
        with Image.open(p) as img:
            shrink_image(img, quality_id).save(buf, format="PNG", optimize=True)
        total += buf.tell()
    return round(total / len(picked) * len(paths))
