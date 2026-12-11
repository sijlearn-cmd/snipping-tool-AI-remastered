"""Tests for the local OCR engine module (card 66). The normal suite uses a fake engine."""

from __future__ import annotations

import subprocess
import sys
import zipfile

import pytest
from PIL import Image, ImageDraw, ImageFont

from snapdoc import ocr, ocr_models
from snapdoc.ocr_types import TextBox


@pytest.fixture(autouse=True)
def _reset_engine():
    """Every test starts and ends with no engine set."""
    ocr.set_engine(None)
    yield
    ocr.set_engine(None)


def _quad(x, y, w, h):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def test_import_is_lazy():
    code = "import sys, snapdoc.ocr; bad = [m for m in sys.modules if m.startswith('rapidocr')]; print(bad)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_fake_engine_boxes():
    lines = [
        (_quad(200.4, 100.2, 80.6, 20), "second line right", 0.9),
        (_quad(10, 100, 100, 20), "second line left", 0.8),
        (_quad(10, 10, 150, 20), "first line", 0.95),
    ]
    ocr.set_engine(lambda img: lines)
    boxes = ocr.recognize(Image.new("RGB", (400, 200), "white"))
    assert [b.text for b in boxes] == ["first line", "second line left", "second line right"]
    assert boxes[0] == TextBox("first line", 10, 10, 150, 20, 0.95)
    assert all(isinstance(v, int) for b in boxes for v in (b.x, b.y, b.w, b.h))


def test_large_image_is_scaled_and_boxes_come_back_in_image_pixels():
    seen = []

    def fake(img):
        seen.append(img.size)
        return [(_quad(100, 50, 200, 40), "hello", 1.0)]

    ocr.set_engine(fake)
    boxes = ocr.recognize(Image.new("RGB", (3840, 2160), "white"))
    assert seen[0][0] == 1920
    assert (boxes[0].x, boxes[0].y, boxes[0].w, boxes[0].h) == (200, 100, 400, 80)


def test_unavailable_message(tmp_path):
    if ocr.available():  # a developer machine may have the real engine installed
        pytest.skip("real engine installed")
    assert not ocr.available()
    with pytest.raises(ocr.OcrUnavailable) as err:
        ocr.recognize(Image.new("RGB", (10, 10)), models=tmp_path)
    assert "download" in str(err.value).lower()


def test_available_with_fake_engine():
    ocr.set_engine(lambda img: [])
    assert ocr.available()


def test_real_engine_reads_email():
    pytest.importorskip("rapidocr_onnxruntime")
    img = Image.new("RGB", (420, 60), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=16)
    except TypeError:  # very old Pillow
        font = ImageFont.load_default()
    d.text((20, 20), "Sign in jane@example.com", fill="black", font=font)
    boxes = ocr.recognize(img)
    hit = [b for b in boxes if "jane@example.com" in b.text.replace(" ", "")]
    assert hit, [b.text for b in boxes]
    b = hit[0]
    assert b.x < 300 and b.x + b.w > 20 and b.y < 40 and b.y + b.h > 20


def test_available_after_unpack(tmp_path, monkeypatch):
    """A tiny fake wheel holding a `rapidocr_onnxruntime` package is unpacked, then found."""
    wheel = tmp_path / "w.whl"
    with zipfile.ZipFile(wheel, "w") as zf:
        zf.writestr("rapidocr_onnxruntime/__init__.py", "")
    data = wheel.read_bytes()
    import hashlib

    entry = ocr_models.ModelFile(
        "w.whl", "https://files.example.test/w.whl", hashlib.sha256(data).hexdigest(), len(data)
    )
    monkeypatch.setattr(ocr_models, "MODEL_FILES", (entry,))
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "pack"))
    monkeypatch.setattr(sys, "path", list(sys.path))  # undo the path change afterwards
    monkeypatch.delitem(sys.modules, "rapidocr_onnxruntime", raising=False)
    if ocr.available():
        pytest.skip("real engine installed")
    import io

    ocr_models.download(opener=lambda url: io.BytesIO(data))
    assert (tmp_path / "pack" / "site" / "rapidocr_onnxruntime" / "__init__.py").is_file()
    assert ocr.available()


def test_one_models_folder(tmp_path, monkeypatch):
    monkeypatch.delenv("SNAPDOC_OCR_DIR", raising=False)
    for xdg in (None, str(tmp_path / "xdg")):
        if xdg is None:
            monkeypatch.delenv("XDG_DATA_HOME", raising=False)
        else:
            monkeypatch.setenv("XDG_DATA_HOME", xdg)
        assert ocr.default_models_dir() == ocr_models.model_dir()
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "own"))
    assert ocr.default_models_dir() == ocr_models.model_dir() == tmp_path / "own"
