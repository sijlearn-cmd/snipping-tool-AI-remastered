"""App entry point: --self-test and --version (what the Windows build checks), and the icon."""

import sys

import pytest
from PIL import Image
from pypdf import PdfReader

from snapdoc import icon, ocr, ocr_models, selftest
from snapdoc.gui import app


def test_selftest_writes_both_formats(tmp_path):
    docx, pdf = selftest.run(tmp_path)
    assert docx.exists() and pdf.exists()
    assert len(PdfReader(str(pdf)).pages) == 1 + len(selftest.SHOTS)


@pytest.fixture
def fake_home(tmp_path, monkeypatch):
    # Keep the log file out of the real Documents folder.
    monkeypatch.setattr(app.session, "default_base_dir", lambda: tmp_path / "SnapDoc")
    return tmp_path


def test_main_self_test_exit_code(fake_home, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["snapdoc", "--self-test", str(fake_home / "out")])
    with pytest.raises(SystemExit) as e:
        app.main()
    assert e.value.code == 0
    assert (fake_home / "out" / "sample.pdf").exists()
    assert (fake_home / "SnapDoc" / "snapdoc.log").exists()


def test_main_version(fake_home, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["snapdoc", "--version"])
    with pytest.raises(SystemExit):
        app.main()
    assert "SnapDoc" in capsys.readouterr().out


def test_icon_has_all_windows_sizes(tmp_path):
    p = icon.write_ico(tmp_path / "a.ico")
    with Image.open(p) as im:
        assert {(n, n) for n in icon.ICO_SIZES} <= set(im.info["sizes"])


@pytest.fixture
def fake_pack(monkeypatch, tmp_path):
    """No network: `download` is recorded, and the engine is set per test."""
    calls = []
    monkeypatch.setattr(ocr_models, "download", lambda progress=None, opener=None: calls.append(opener))
    monkeypatch.delenv("SNAPDOC_OCR_DIR", raising=False)
    monkeypatch.setattr(ocr, "_engine", None)
    yield calls
    ocr.set_engine(None)


def test_selftest_ocr_passes_with_engine(tmp_path, fake_pack, capsys):
    opener = object()
    box = [(0, 0), (10, 0), (10, 5), (0, 5)]
    ocr.set_engine(lambda img: [(box, "alice@example.com", 0.99)])
    selftest.run(tmp_path, ocr_check=True, opener=opener)
    assert fake_pack == [opener]
    assert "OCR self-test passed" in capsys.readouterr().out


def test_selftest_ocr_fails_without_text(tmp_path, fake_pack):
    ocr.set_engine(lambda img: [])
    with pytest.raises(selftest.OcrSelfTestError, match="expected 'alice@example.com'"):
        selftest.check_ocr()


def test_selftest_default_uses_no_network(tmp_path, monkeypatch, fake_pack):
    def boom(*a, **k):
        raise AssertionError("network used")

    monkeypatch.setattr(ocr_models, "download", boom)
    monkeypatch.setattr(ocr_models, "urlopen", boom)
    monkeypatch.setattr(sys, "argv", ["snapdoc", "--self-test", str(tmp_path)])
    docx, pdf = selftest.run(tmp_path)
    assert docx.exists() and pdf.exists()
