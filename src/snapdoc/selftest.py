"""Build a sample report from generated screenshots. No screen or Qt needed.

Used by:
- `snapdoc --self-test <folder>`: proves an installed copy can export (the Windows build runs it);
- `scripts/make_sample_report.py`: the sample report CI uploads.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from snapdoc.export import export_docx, export_pdf
from snapdoc.imaging import Box, Highlight, Resize
from snapdoc.model import ReportSettings, Step

SHOTS = [
    ("Open the login page", (1920, 1080), (52, 101, 164)),
    ("Enter credentials and press Sign in", (1440, 900), (46, 139, 87)),
    ("Long search results page (tall capture)", (900, 2600), (160, 82, 45)),
    ("Order confirmation dialog", (640, 420), (120, 60, 160)),
]


def fake_screenshot(size, color, label) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 56), fill=color)
    d.text((20, 20), label, fill="white")
    for i in range(0, h - 120, 46):
        d.rectangle((30, 90 + i, 30 + (i * 37) % (w - 260) + 200, 108 + i), fill=(215, 220, 228))
    d.rectangle((w - 200, h - 80, w - 30, h - 30), outline=color, width=3)
    d.text((w - 170, h - 62), "Submit", fill=color)
    return img


def run(out_dir: str | Path) -> list[Path]:
    """Write sample.docx and sample.pdf into out_dir; returns their paths."""
    out = Path(out_dir)
    (out / "images").mkdir(parents=True, exist_ok=True)
    steps = []
    for i, (caption, size, color) in enumerate(SHOTS, 1):
        p = out / "images" / f"{i:02d}.png"
        fake_screenshot(size, color, caption).save(p)
        steps.append(Step(str(p), caption))
    # Exercise the editing layer too, so the packaged app proves annotations and resize work.
    steps[0].annotations = [Highlight(20, 90, 620, 30), Box(1700, 1000, 190, 60)]
    steps[1].operations = [Resize(max_width=1000)]
    s = ReportSettings(
        title="Sample: Checkout flow",
        tester="CI Bot",
        environment="Chrome 131 / Staging",
        description="Sample report generated automatically to check the layout.",
        header_text="SnapDoc sample",
        footer_text="Confidential – Internal use",
        watermark_on=True,
        watermark_text="SAMPLE",
    )
    paths = [out / "sample.docx", out / "sample.pdf"]
    export_docx(steps, s, str(paths[0]))
    export_pdf(steps, s, str(paths[1]))
    return paths
