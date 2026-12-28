"""The no-GUI report builder (snapdoc-report / report_from_folder.py)."""

import subprocess
import sys
from pathlib import Path

import pytest
from pypdf import PdfReader

from snapdoc import cli

ROOT = Path(__file__).resolve().parents[1]


def test_caption_from_filename():
    assert cli.caption_from_filename("01_add-to_cart") == "add to cart"
    assert cli.caption_from_filename("login") == "login"


def test_builds_pdf_in_name_order(tmp_path, make_png):
    make_png("02_second.png")
    make_png("01_first.png")
    (tmp_path / "notes.txt").write_text("ignored")
    out = tmp_path / "r.pdf"
    assert cli.main([str(tmp_path), "--pdf", "-o", str(out), "--watermark", "DRAFT"]) == 0
    pdf = PdfReader(str(out))
    assert len(pdf.pages) == 3
    assert "Step 1: first" in pdf.pages[1].extract_text()


def test_empty_folder_errors(tmp_path):
    with pytest.raises(SystemExit):
        cli.main([str(tmp_path)])


def test_legacy_script_still_works(tmp_path, make_png):
    make_png("01_a.png")
    out = tmp_path / "r.docx"
    subprocess.run(
        [sys.executable, str(ROOT / "report_from_folder.py"), str(tmp_path), "-o", str(out)], check=True
    )
    assert out.exists()


def test_template_option(tmp_path, make_png):
    make_png("01_a.png")
    out = tmp_path / "r.pdf"
    cli.main([str(tmp_path), "--pdf", "-o", str(out), "--template", "landscape"])
    assert float(PdfReader(str(out)).pages[0].mediabox.width) / 72 == pytest.approx(11.0)


def test_format_json(tmp_path, make_png):
    make_png("01_a.png")
    assert cli.main([str(tmp_path), "--format", "json", "--title", "T"]) == 0
    assert (tmp_path / "T.json").exists()
    assert (tmp_path / "T_json_images").is_dir()


def test_every_exporter_is_a_choice(tmp_path, make_png):
    from snapdoc.export import EXPORTERS

    make_png("01_a.png")
    for kind in EXPORTERS:
        out = tmp_path / f"out_{kind}.{kind}"
        assert cli.main([str(tmp_path), "--format", kind, "-o", str(out)]) == 0
        assert out.exists()


def test_pdf_flag_still_works(tmp_path, make_png):
    make_png("01_a.png")
    assert cli.main([str(tmp_path), "--pdf", "--title", "T"]) == 0
    assert (tmp_path / "T.pdf").exists()


def test_pdf_and_format_conflict(tmp_path, make_png, capsys):
    make_png("01_a.png")
    with pytest.raises(SystemExit) as e:
        cli.main([str(tmp_path), "--pdf", "--format", "json"])
    assert e.value.code == 2
    assert "not allowed with" in capsys.readouterr().err


def test_unknown_format_exits_2(tmp_path, make_png, capsys):
    make_png("01_a.png")
    with pytest.raises(SystemExit) as e:
        cli.main([str(tmp_path), "--format", "xml"])
    assert e.value.code == 2
    err = capsys.readouterr().err
    assert "json" in err and "docx" in err


def test_output_path_and_default_extension(tmp_path, make_png):
    make_png("01_a.png")
    out = tmp_path / "custom.json"
    assert cli.main([str(tmp_path), "--format", "json", "-o", str(out)]) == 0
    assert out.exists()
    assert cli.main([str(tmp_path), "--format", "md", "--title", "T"]) == 0
    assert (tmp_path / "T.md").exists()
