"""Report templates: built-ins, user JSON files, and that exporters follow them."""

import pytest
from docx import Document as DocxDocument
from pypdf import PdfReader

from snapdoc.export import export_docx, export_pdf, templates
from snapdoc.export.common import fit_image


def test_builtins_have_unique_ids():
    assert {"standard", "a4", "landscape", "compact"} <= set(templates.BUILTIN)


def test_landscape_swaps_page_size():
    t = templates.BUILTIN["landscape"]
    assert t.page_size_in() == (11.0, 8.5)


def test_unknown_id_falls_back_to_standard():
    assert templates.get("nope") is templates.STANDARD


def test_user_templates_from_json(tmp_path):
    (tmp_path / "acme.json").write_text(
        '{"id": "acme", "name": "ACME", "page_size": "a4", "accent": "#C62828"}'
    )
    (tmp_path / "broken.json").write_text("{ not json")
    (tmp_path / "noid.json").write_text('{"name": "x"}')
    found = templates.load_user_templates(tmp_path)
    assert list(found) == ["acme"]  # broken files are skipped, not fatal
    assert found["acme"].page_size == "a4" and found["acme"].margin_side_in == 1.0  # defaults filled in
    assert "acme" in templates.available(tmp_path)


def test_fit_image_limits_upscale():
    w, h = fit_image((96, 48), (6.5, 8.0), max_upscale=1.5)  # natural size 1 x 0.5 in
    assert (w, h) == pytest.approx((1.5, 0.75))
    w, h = fit_image((3840, 960), (6.5, 8.0))  # wide: limited by width
    assert w == pytest.approx(6.5)


@pytest.mark.parametrize("tid", ["standard", "a4", "landscape", "compact"])
def test_pdf_page_size_follows_template(tmp_path, sample_steps, settings, tid):
    t = templates.BUILTIN[tid]
    out = tmp_path / "r.pdf"
    export_pdf(sample_steps, settings, str(out), t)
    box = PdfReader(str(out)).pages[0].mediabox
    assert (float(box.width) / 72, float(box.height) / 72) == pytest.approx(t.page_size_in(), abs=0.01)


@pytest.mark.parametrize("tid", ["standard", "landscape"])
def test_docx_page_size_follows_template(tmp_path, sample_steps, settings, tid):
    t = templates.BUILTIN[tid]
    out = tmp_path / "r.docx"
    export_docx(sample_steps, settings, str(out), t)
    sec = DocxDocument(str(out)).sections[0]
    assert (sec.page_width.inches, sec.page_height.inches) == pytest.approx(t.page_size_in(), abs=0.01)
    for shape in DocxDocument(str(out)).inline_shapes:
        assert shape.width.inches <= t.content_size_in()[0] + 0.01


def test_settings_template_used_when_none_passed(tmp_path, sample_steps, settings):
    settings.template = "landscape"
    out = tmp_path / "r.pdf"
    export_pdf(sample_steps, settings, str(out))
    assert float(PdfReader(str(out)).pages[0].mediabox.width) / 72 == pytest.approx(11.0)
