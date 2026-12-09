"""OCR spike for ADR 0004 (card 63). A developer script: the app never imports it.

It draws three made-up UI screenshots (Pillow text at 11, 13 and 16 px; light and dark themes)
holding sensitive-looking values, runs every OCR engine that is installed, and prints per engine:
the share of values read exactly, seconds per image and install size.

    python scripts/ocr_spike.py            # prints a Markdown table
    python scripts/ocr_spike.py --save DIR # also writes the three PNGs to DIR

Engines tried (each one is skipped when it is not installed):
- rapidocr_onnxruntime 1.x  (pip install rapidocr_onnxruntime)
- rapidocr 3.x              (pip install rapidocr onnxruntime)
- Tesseract                 (the `tesseract` program, e.g. apt-get install tesseract-ocr)
- Windows.Media.Ocr         (Windows only: pip install winocr)
"""

from __future__ import annotations

import argparse
import importlib.metadata as md
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Made-up values only (test card number, example domains, a sample IBAN from the IBAN registry).
VALUES = {
    "email": "jane.doe@example.com",
    "phone": "+44 20 7946 0958",
    "card": "4111 1111 1111 1111",
    "iban": "GB82 WEST 1234 5698 7654 32",
    "api_key": "demo-key-7Hq2LyjWDarjtT1zdp7dc0X",
}
SCREENS = [(11, "light"), (13, "dark"), (16, "light")]  # (font px, theme)
THEMES = {"light": ("#ffffff", "#1f2328"), "dark": ("#1e1e1e", "#e6e6e6")}

Engine = Callable[[Image.Image], str]


def _font(px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("DejaVuSans.ttf", "arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default(px)


def draw_screen(px: int, theme: str) -> Image.Image:
    """A 1920x1080 'settings page' with a title bar, labels and the values in form fields."""
    bg, fg = THEMES[theme]
    img = Image.new("RGB", (1920, 1080), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1920, 40), fill="#2b579a")
    d.text((16, 12), "Customer account - Settings", font=_font(px), fill="#ffffff")
    y = 120
    for label, value in VALUES.items():
        d.text((80, y), label.replace("_", " ").title(), font=_font(px), fill=fg)
        d.rectangle((300, y - 6, 900, y + px + 8), outline="#8c8c8c")
        d.text((310, y), value, font=_font(px), fill=fg)
        y += px * 4
    d.text((80, y + 40), "Lorem ipsum: last login 2026-12-09 10:15 from Chrome 131.", font=_font(px), fill=fg)
    return img


def _norm(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()


def score(text: str) -> int:
    """How many VALUES appear exactly in the OCR text (spaces ignored, case-insensitive)."""
    flat = _norm(text)
    return sum(_norm(v) in flat for v in VALUES.values())


def _dist_mb(*names: str) -> float:
    total = 0
    for name in names:
        try:
            files = md.distribution(name).files or []
        except md.PackageNotFoundError:
            continue
        for f in files:
            p = Path(str(f.locate()))
            if p.is_file():
                total += p.stat().st_size
    return total / 1e6


def _rapidocr_v1() -> tuple[Engine, float] | None:
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore[import-not-found]
    except ImportError:
        return None
    import numpy as np

    ocr = RapidOCR()

    def run(img: Image.Image) -> str:
        result, _ = ocr(np.asarray(img))
        return "\n".join(r[1] for r in result or [])

    deps = (
        "rapidocr_onnxruntime",
        "onnxruntime",
        "opencv-python",
        "opencv-python-headless",
        "numpy",
        "shapely",
    )
    return run, _dist_mb(*deps)


def _rapidocr_v3() -> tuple[Engine, float] | None:
    try:
        from rapidocr import RapidOCR  # type: ignore[import-not-found]
    except ImportError:
        return None
    import numpy as np

    ocr = RapidOCR()

    def run(img: Image.Image) -> str:
        out = ocr(np.asarray(img))
        return "\n".join(out.txts or [])

    return run, _dist_mb("rapidocr", "onnxruntime", "opencv-python-headless", "numpy", "shapely")


def _tesseract() -> tuple[Engine, float] | None:
    exe = shutil.which("tesseract")
    if not exe:
        return None

    def run(img: Image.Image) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.png"
            img.save(path)
            done = subprocess.run([exe, str(path), "stdout"], capture_output=True, text=True, check=False)
            return done.stdout

    return run, Path(exe).stat().st_size / 1e6  # program only; language data is extra


def _windows_ocr() -> tuple[Engine, float] | None:
    try:
        import winocr  # type: ignore[import-not-found]
    except ImportError:
        return None

    def run(img: Image.Image) -> str:
        return str(winocr.recognize_pil_sync(img, "en")["text"])

    return run, 0.0  # built into Windows


ENGINES = {
    "RapidOCR 1.x (onnxruntime)": _rapidocr_v1,
    "RapidOCR 3.x": _rapidocr_v3,
    "Tesseract": _tesseract,
    "Windows.Media.Ocr": _windows_ocr,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--save", type=Path, help="folder to write the test screenshots to")
    args = parser.parse_args(argv)
    screens = [draw_screen(px, theme) for px, theme in SCREENS]
    if args.save:
        args.save.mkdir(parents=True, exist_ok=True)
        for (px, theme), img in zip(SCREENS, screens, strict=True):
            img.save(args.save / f"ocr_{px}px_{theme}.png")

    print("| Engine | Values read exactly | Seconds per image | Install size |")
    print("|---|---|---|---|")
    found = 0
    for name, load in ENGINES.items():
        loaded = load()
        if loaded is None:
            print(f"| {name} | not installed | - | - |")
            continue
        found += 1
        run, size_mb = loaded
        run(screens[0])  # warm-up: first call loads the models
        hits, start = 0, time.perf_counter()
        for img in screens:
            hits += score(run(img))
        secs = (time.perf_counter() - start) / len(screens)
        pct = 100 * hits / (len(VALUES) * len(screens))
        print(f"| {name} | {pct:.0f}% | {secs:.2f} | {size_mb:.0f} MB |")
    if not found:
        print("\nNo OCR engine installed: see the module docstring for install commands.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
