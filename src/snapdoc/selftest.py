"""Build a sample report from generated screenshots. No screen or Qt needed.

Used by:
- `snapdoc --self-test <folder>`: proves an installed copy can export (the Windows build runs it);
- `scripts/make_sample_report.py`: the sample report CI uploads.
"""

from __future__ import annotations

import os
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from snapdoc import element_info, ocr, ocr_models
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


OCR_TEXT = "alice@example.com"


class OcrSelfTestError(Exception):
    """The text-recognition pack did not read the test image; the message says why."""


@contextmanager
def _pack_folder() -> Iterator[None]:
    """Use `SNAPDOC_OCR_DIR` if the caller set it (CI caches that folder), else a throwaway one."""
    if os.environ.get("SNAPDOC_OCR_DIR"):
        yield
        return
    with tempfile.TemporaryDirectory(prefix="snapdoc-ocr-") as tmp:
        os.environ["SNAPDOC_OCR_DIR"] = tmp
        try:
            yield
        finally:
            del os.environ["SNAPDOC_OCR_DIR"]


def _ocr_image() -> Image.Image:
    img = Image.new("RGB", (600, 120), "white")
    try:
        font = ImageFont.load_default(size=40)
    except TypeError:  # Pillow older than 10.1 has only the small bitmap font
        font = ImageFont.load_default()
    ImageDraw.Draw(img).text((20, 35), OCR_TEXT, fill="black", font=font)
    return img


def check_ocr(opener=None) -> str:
    """Download the real pack, read `OCR_TEXT` from a drawn image; return a pass line or raise.

    Opt-in (`--self-test out --ocr`): it is the only self-test step that uses the network.
    `opener` is a test seam for the download.
    """
    with _pack_folder():
        try:
            ocr_models.download(opener=opener)
            found = " ".join(b.text for b in ocr.recognize(_ocr_image()))
        except (ocr_models.ModelDownloadError, ocr.OcrUnavailable) as err:
            raise OcrSelfTestError(f"OCR self-test failed: pack not usable ({err})") from err
    if OCR_TEXT not in found.replace(" ", "").lower():
        raise OcrSelfTestError(f"OCR self-test failed: expected {OCR_TEXT!r}, read {found!r}")
    return f"OCR self-test passed: read {OCR_TEXT!r}"


class UiaSelfTestError(Exception):
    """The Windows UI Automation wrapper could not be loaded; the message says why."""


def check_uia(platform: str | None = None, element_module=None) -> str | None:
    """On Windows, prove the UI Automation wrapper loads (smart captions need it); else return None.

    "No control has focus" is fine; "the wrapper can't load" raises `UiaSelfTestError`.
    `element_info.focused_element` hides load errors (it returns None), so the wrapper is created
    here first. `platform` and `element_module` are test seams.
    """
    if (platform or sys.platform) != "win32":
        return None
    module = element_module or element_info
    com = module._ComInit()  # COM must be started on the thread that uses it
    try:
        module._ComUia()  # imports comtypes and loads comtypes.gen.UIAutomationClient
    except Exception as err:
        raise UiaSelfTestError(f"UI Automation self-test failed: wrapper not usable ({err})") from err
    finally:
        com.close()
    module.focused_element()  # smoke call; None (nothing focused, or too slow) is fine
    return "UI Automation self-test passed: wrapper loaded"


class PdfFontsSelfTestError(Exception):
    """A PDF font or the shaping library is missing from this copy; the message says which."""


def check_pdf_fonts() -> str:
    """Prove the bundled PDF fonts and `uharfbuzz` are installed and work; return a pass line or raise.

    Without `uharfbuzz` ReportLab draws Nepali unjoined and reports nothing, so it must be checked here.
    """
    from snapdoc.export import pdf_fonts

    found = pdf_fonts.problems()
    if found:
        raise PdfFontsSelfTestError(f"PDF font self-test failed: {'; '.join(found)}")
    return "PDF font self-test passed: 5 fonts loaded, Nepali letters join"


def run(out_dir: str | Path, ocr_check: bool | None = None, opener=None) -> list[Path]:
    """Write sample.docx and sample.pdf into out_dir; returns their paths.

    With `ocr_check` (default: `--ocr` on the command line) it also runs `check_ocr`.
    Without it nothing touches the network.
    """
    if ocr_check is None:
        ocr_check = "--ocr" in sys.argv[1:]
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
    print(check_pdf_fonts())
    export_docx(steps, s, str(paths[0]))
    export_pdf(steps, s, str(paths[1]))
    uia_line = check_uia()
    if uia_line:
        print(uia_line)
    if ocr_check:
        print(check_ocr(opener))
    return paths
