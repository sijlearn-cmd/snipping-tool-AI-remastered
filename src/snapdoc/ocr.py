"""Local text recognition (OCR): find the text in a screenshot, on this PC only (ADR 0004).

No Qt. The engine (RapidOCR + ONNX Runtime) is imported on the first `recognize`, never at
import time, so SnapDoc starts and every other feature works without it. The engine files come
from the optional download pack (card 67) in a per-user folder, or from the `ocr` extra in
development. Nothing here touches the network.
"""

from __future__ import annotations

import importlib
import importlib.util
import os
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from PIL import Image

from snapdoc import ocr_models
from snapdoc.ocr_types import TextBox

# What an engine returns for one image: (four corner points, text, confidence) per line.
Line = tuple[Sequence[Sequence[float]], str, float]
Engine = Callable[[Image.Image], Sequence[Line]]

MAX_WIDTH = 1920  # wider images are scaled down first (ADR 0004: limits time and memory)
_MODULE = "rapidocr_onnxruntime"
_MESSAGE = (
    "Text recognition is not available. It needs a one-time download (about 95 MB) of the "
    "text recognition pack. Everything else in SnapDoc works without it."
)

_engine: Engine | None = None
_dll_dirs: dict[str, Any] = {}  # kept so Windows does not drop the added DLL folders


class OcrUnavailable(Exception):
    """The engine or its files are missing; the message is safe to show to the tester."""


def default_models_dir() -> Path:
    """Per-user folder of the downloaded pack (no admin rights needed); one function, in `ocr_models`."""
    return ocr_models.model_dir()


def set_engine(engine: Engine | None) -> None:
    """Test seam: use `engine` instead of the real library (None puts the real one back)."""
    global _engine
    _engine = engine


def _add_to_path(models: Path | None) -> None:
    """Put the unpacked pack (`<folder>/site`) on `sys.path`, and its DLL folders on Windows."""
    site = (models if models is not None else default_models_dir()) / "site"
    if not site.is_dir():
        return
    if str(site) not in sys.path:
        sys.path.insert(0, str(site))
        importlib.invalidate_caches()
    if sys.platform == "win32":  # Python 3.8+ does not search PATH for DLLs (os.add_dll_directory)
        for sub in (Path("onnxruntime") / "capi", Path("cv2")):
            if (site / sub).is_dir() and str(site / sub) not in _dll_dirs:
                _dll_dirs[str(site / sub)] = os.add_dll_directory(str(site / sub))


def available(models: Path | None = None) -> bool:
    """True if an engine can run. Never loads the engine and never uses the network."""
    if _engine is not None:
        return True
    _add_to_path(models)
    try:
        return importlib.util.find_spec(_MODULE) is not None
    except (ImportError, ValueError):
        return False


def _real_engine(models: Path | None) -> Engine:
    _add_to_path(models)
    try:
        module = importlib.import_module(_MODULE)
        ocr: Any = module.RapidOCR()
        import numpy as np
    except Exception as exc:  # missing files, broken wheels, no DLL: all mean "not available"
        raise OcrUnavailable(_MESSAGE) from exc

    def run(img: Image.Image) -> Sequence[Line]:
        found, _elapsed = ocr(np.asarray(img.convert("RGB"))[:, :, ::-1])  # RapidOCR wants BGR
        return [(box, str(text), float(score)) for box, text, score in (found or [])]

    return run


def _reading_order(boxes: list[TextBox]) -> list[TextBox]:
    """Top to bottom; boxes whose vertical centres are close share a row, then left to right."""
    rows: list[list[TextBox]] = []
    for b in sorted(boxes, key=lambda t: (t.y + t.h / 2, t.x)):
        if rows:
            first = rows[-1][0]
            if abs((b.y + b.h / 2) - (first.y + first.h / 2)) <= max(first.h, b.h) / 2:
                rows[-1].append(b)
                continue
        rows.append([b])
    return [b for row in rows for b in sorted(row, key=lambda t: t.x)]


def recognize(img: Image.Image, models: Path | None = None) -> list[TextBox]:
    """Text found in `img`, boxes in the image's own pixels, in reading order.

    `models=None` means the default pack folder. Raises `OcrUnavailable` if there is no engine.
    """
    global _engine
    if _engine is None:
        _engine = _real_engine(models)
    scale = 1.0
    work = img
    if img.width > MAX_WIDTH:
        scale = img.width / MAX_WIDTH
        work = img.resize((MAX_WIDTH, max(1, round(img.height / scale))), Image.Resampling.LANCZOS)
    boxes: list[TextBox] = []
    for quad, text, score in _engine(work):
        if not text.strip():
            continue
        xs = [p[0] * scale for p in quad]
        ys = [p[1] * scale for p in quad]
        left, top = round(min(xs)), round(min(ys))
        boxes.append(TextBox(text, left, top, round(max(xs)) - left, round(max(ys)) - top, float(score)))
    return _reading_order(boxes)
