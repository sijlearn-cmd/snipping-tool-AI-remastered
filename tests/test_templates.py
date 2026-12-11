"""Report templates: built-ins, user JSON files, and that exporters follow them."""

import pytest
from docx import Document as DocxDocument
from pypdf import PdfReader

from snapdoc.colours import contrast_ratio
from snapdoc.export import export_docx, export_html, export_pdf, templates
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


# --- card 28: layout settings and logo lookup ---


def _png(path, size=(20, 10)):
    from PIL import Image

    Image.new("RGB", size, "red").save(path)
    return path


def test_report_settings_layout_defaults():
    from snapdoc.model import ReportSettings

    s = ReportSettings()
    assert (s.cover_page, s.table_of_contents, s.steps_per_page, s.logo_path) == (False, False, 1, "")


def test_old_settings_dict_loads_with_defaults():
    from snapdoc.model import ReportSettings

    s = ReportSettings.from_dict({"title": "Old", "template": "a4"})
    assert s.title == "Old" and s.cover_page is False and s.steps_per_page == 1 and s.logo_path == ""


def test_user_template_relative_logo_resolved(tmp_path):
    import json

    _png(tmp_path / "acme.png")
    (tmp_path / "acme.json").write_text(json.dumps({"id": "acme", "logo": "acme.png"}))
    t = templates.load_user_templates(tmp_path)["acme"]
    assert t.logo == str((tmp_path / "acme.png").resolve())


def test_logo_file_missing_or_not_image_returns_none(tmp_path, caplog):
    from snapdoc.export.common import logo_file
    from snapdoc.model import ReportSettings

    fake = tmp_path / "fake.png"
    fake.write_text("not an image")
    (tmp_path / "folder.png").mkdir()
    for bad in (tmp_path / "missing.png", fake, tmp_path / "folder.png"):
        with caplog.at_level("WARNING"):
            assert logo_file(ReportSettings(logo_path=str(bad)), templates.STANDARD) is None
    assert "Ignoring logo" in caplog.text


def test_settings_logo_overrides_template(tmp_path):
    from dataclasses import replace

    from snapdoc.export.common import logo_file
    from snapdoc.model import ReportSettings

    a, b = _png(tmp_path / "a.png"), _png(tmp_path / "b.png")
    t = replace(templates.STANDARD, logo=str(a))
    assert logo_file(ReportSettings(), t) == a
    assert logo_file(ReportSettings(logo_path=str(b)), t) == b


def test_logo_size_caps_width():
    from snapdoc.export.common import logo_size_in

    w, h = logo_size_in((2000, 100), 0.5, 3.0)
    assert w == pytest.approx(3.0) and h == pytest.approx(0.15)
    assert logo_size_in((100, 100), 0.5, 3.0) == (0.5, 0.5)


def test_step_pages_pairs_and_odd_count():
    from snapdoc.export.common import step_pages

    assert step_pages(5, 2) == [[0, 1], [2, 3], [4]]
    assert step_pages(3, 1) == [[0], [1], [2]]
    assert step_pages(3, 7) == [[0], [1], [2]]
    assert step_pages(0, 2) == []


# --- card 97: "Navy and sky" template ---


def test_navy_sky_template_listed():
    t = templates.available()["navy_sky"]
    assert t.name == "Navy and sky (Letter)"
    assert (t.accent, t.table_fill, t.table_border, t.muted) == ("#003057", "#E6F4FB", "#0076BC", "#5C5D60")
    assert t.page_size == "letter"
    assert t.status_pass == templates.STANDARD.status_pass  # status colours keep their meaning


def test_navy_sky_contrast():
    t = templates.BUILTIN["navy_sky"]
    assert contrast_ratio(t.accent, "#FFFFFF") >= 4.5
    assert contrast_ratio(t.muted, "#FFFFFF") >= 4.5
    assert contrast_ratio(t.table_border, "#FFFFFF") >= 3.0  # decorative border


def test_unknown_template_falls_back():
    # a session saved with "navy_sky" and opened in a build without it
    assert templates.get("navy_sky_from_the_future") is templates.STANDARD


def test_navy_sky_exports_use_its_colours(tmp_path, sample_steps, settings):
    t = templates.BUILTIN["navy_sky"]
    html = export_html(sample_steps, settings, str(tmp_path / "r.html"), t)
    text = (tmp_path / "r.html").read_text(encoding="utf-8")
    assert html and "#003057" in text and "#E6F4FB" in text and "#0076BC" in text

    out = tmp_path / "r.docx"
    export_docx(sample_steps, settings, str(out), t)
    doc = DocxDocument(str(out))
    assert str(doc.styles["Heading 1"].font.color.rgb) == "003057"
    assert 'w:fill="E6F4FB"' in doc.element.xml

    pdf = tmp_path / "r.pdf"
    export_pdf(sample_steps, settings, str(pdf), t)
    assert pdf.stat().st_size > 0
