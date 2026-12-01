"""HTML export: one self-contained page with every screenshot embedded."""

import re

from snapdoc.export import export, export_html
from snapdoc.imaging import Box


def _build(tmp_path, steps, settings):
    out = tmp_path / "report.html"
    export_html(steps, settings, str(out))
    return out.read_text(encoding="utf-8")


def test_file_and_captions(tmp_path, sample_steps, settings):
    page = _build(tmp_path, sample_steps, settings)
    assert page.startswith("<!DOCTYPE html>")
    for text in (
        "Checkout flow",
        "Sam Tester",
        "Step 1: Open the login page",
        "Step 3",
        "ACME QA",
        "Internal use",
    ):
        assert text in page


def test_images_embedded_offline(tmp_path, sample_steps, settings):
    page = _build(tmp_path, sample_steps, settings)
    assert len(re.findall(r'<img src="data:image/png;base64,', page)) == len(sample_steps)
    assert "http://" not in page and "https://" not in page  # nothing to download


def test_user_text_is_escaped(tmp_path, sample_steps, settings):
    sample_steps[0].caption = "<script>alert(1)</script>"
    settings.title = 'A & B "quoted"'
    page = _build(tmp_path, sample_steps, settings)
    assert "<script>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "A &amp; B" in page


def test_watermark_only_when_on(tmp_path, sample_steps, settings):
    assert "WMTEST" not in _build(tmp_path, sample_steps, settings)
    settings.watermark_on = True
    assert 'class="watermark"' in _build(tmp_path, sample_steps, settings)


def test_annotated_step_is_rendered(tmp_path, sample_steps, settings):
    sample_steps[0].annotations.append(Box(10, 10, 50, 50))
    page = _build(tmp_path, sample_steps, settings)
    assert page.count("data:image/png;base64,") == len(sample_steps)


def test_registered(tmp_path, sample_steps, settings):
    out = tmp_path / "r.html"
    assert export("html", sample_steps, settings, str(out)) == str(out)
    assert out.exists()
