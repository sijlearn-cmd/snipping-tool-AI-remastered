"""Report size budget: Word, PDF and HTML follow `image_quality`; Markdown and JSON keep full size (card 59)."""

from __future__ import annotations

import random
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from snapdoc.export.common import prepared_images
from snapdoc.export.docx_export import export_docx
from snapdoc.export.html_export import export_html
from snapdoc.export.json_export import export_json
from snapdoc.export.markdown_export import export_markdown
from snapdoc.export.pdf_export import export_pdf
from snapdoc.imaging.annotations import Box
from snapdoc.model import ReportSettings, Step

MB = 1024 * 1024
SIZE = (2560, 1440)
BUDGET_MB = {"docx": 5, "pdf": 6, "html": 5}
EXPORTERS = {"docx": export_docx, "pdf": export_pdf, "html": export_html}


def _photo(size: tuple[int, int]) -> Image.Image:
    """A photo-like area: smooth colour blobs plus fine grain (compresses badly as 24-bit PNG)."""
    channels = []
    for _ in range(3):
        blobs = ImageOps.autocontrast(Image.effect_noise(size, 100).filter(ImageFilter.GaussianBlur(12)))
        channels.append(Image.blend(blobs, Image.effect_noise(size, 30), 0.15))
    return Image.merge("RGB", channels)


def _screenshot(path: Path, seed: int) -> str:
    """A 2560 x 1440 fake screenshot: flat UI, lines of 'text' and a noisy photo-like area."""
    rng = random.Random(seed)
    img = Image.new("RGB", SIZE, "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, SIZE[0], 80), fill=(70, 120, 200))
    for i in range(40):
        y = 120 + i * 30
        d.text((40, y), "".join(rng.choice("abcdefgh ijklmnop") for _ in range(70)), fill="black")
    img.paste(_photo((1500, 800)), (600, 300))
    img.save(path)
    return str(path)


@pytest.fixture(scope="module")
def steps(tmp_path_factory) -> list[Step]:
    folder = tmp_path_factory.mktemp("shots")
    return [Step(_screenshot(folder / f"{i}.png", i), f"Step {i}") for i in range(7)]


def _export(fmt: str, steps: list[Step], folder: Path, quality: str) -> Path:
    out = folder / f"report-{quality}.{fmt}"
    EXPORTERS[fmt](steps, ReportSettings(image_quality=quality), str(out))
    return out


@pytest.mark.parametrize("fmt", ["docx", "pdf", "html"])
def test_standard_report_within_budget(fmt, steps, tmp_path):
    out = _export(fmt, steps, tmp_path, "standard")
    size = out.stat().st_size
    if fmt == "html":  # HTML may keep images in a folder next to it
        size += sum(p.stat().st_size for p in tmp_path.rglob("*") if p.is_file() and p != out)
    assert size <= BUDGET_MB[fmt] * MB


def test_original_is_much_bigger(steps, tmp_path):
    standard = _export("docx", steps, tmp_path, "standard").stat().st_size
    original = _export("docx", steps, tmp_path, "original").stat().st_size
    assert original >= 3 * standard


def test_prepared_images_defaults_to_original(steps):
    with prepared_images(steps[:1]) as images:
        assert images == [steps[0].image_path]


def test_prepared_images_shrinks(steps):
    with prepared_images(steps[:1], "standard") as images:
        with Image.open(images[0]) as img:
            assert img.width <= 1600


def test_marks_drawn_before_shrink(tmp_path):
    shot = tmp_path / "shot.png"
    Image.new("RGB", SIZE, "white").save(shot)
    step = Step(str(shot), "marked", annotations=[Box(100, 100, 2000, 1000, color="#FF0000", width=40)])
    with prepared_images([step], "standard") as images:
        with Image.open(images[0]).convert("RGB") as img:
            assert img.width <= 1600
            reds = [c for _, c in img.getcolors(maxcolors=1 << 20) if c[0] > 200 and c[1] < 60 and c[2] < 60]
            assert reds  # the mark's colour survived the shrink


@pytest.mark.parametrize("exporter", [export_markdown, export_json])
def test_markdown_and_json_keep_full_size(exporter, steps, tmp_path):
    out = tmp_path / "report.out"
    exporter(steps[:2], ReportSettings(image_quality="standard"), str(out))
    pngs = list(tmp_path.glob("report.out_images_*/step_*.png"))
    assert len(pngs) == 2
    for png in pngs:
        with Image.open(png) as img:
            assert img.size == SIZE


@pytest.mark.parametrize("quality", ["standard", "original"])
def test_pdf_close_to_word(quality, steps, tmp_path):
    word = _export("docx", steps, tmp_path, quality).stat().st_size
    pdf = _export("pdf", steps, tmp_path, quality).stat().st_size
    assert pdf <= 1.3 * word, f"pdf {pdf / MB:.1f} MB vs word {word / MB:.1f} MB"


@pytest.mark.parametrize("quality", ["standard", "original"])
def test_pdf_image_pixel_size_matches(quality, steps, tmp_path):
    from io import BytesIO
    from zipfile import ZipFile

    from pypdf import PdfReader

    pdf = _export("pdf", steps[:1], tmp_path, quality)
    word = _export("docx", steps[:1], tmp_path, quality)
    with ZipFile(word) as z:
        media = [n for n in z.namelist() if n.startswith("word/media/")]
        with Image.open(BytesIO(z.read(media[0]))) as im:
            word_size = im.size
    pdf_sizes = [
        img.image.size for page in PdfReader(str(pdf)).pages for img in page.images if img.image.width > 500
    ]
    assert pdf_sizes == [word_size]


def test_pdf_pages_render(steps, tmp_path):
    import shutil
    import subprocess

    tool = shutil.which("pdftoppm")
    if not tool:
        pytest.skip("pdftoppm not installed")
    pdf = _export("pdf", steps[:1], tmp_path, "standard")
    subprocess.run([tool, "-png", "-r", "30", str(pdf), str(tmp_path / "page")], check=True)
    assert list(tmp_path.glob("page*.png"))
