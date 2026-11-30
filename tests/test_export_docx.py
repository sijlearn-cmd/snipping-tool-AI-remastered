"""Word export: open the generated file with python-docx and check its contents."""

from docx import Document
from docx.oxml.ns import qn

from snapdoc.export import export_docx


def _build(tmp_path, steps, settings):
    out = tmp_path / "report.docx"
    export_docx(steps, settings, str(out))
    return Document(str(out))


def test_one_page_per_step_plus_cover(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    # Word decides page layout when opening; we check that every step heading starts a new page
    # and that there are no stray manual page breaks (they caused a blank page before).
    starts = [p for p in doc.paragraphs if p.paragraph_format.page_break_before]
    assert [p.text.split(":")[0] for p in starts] == [f"Step {i}" for i in range(1, len(sample_steps) + 1)]
    assert not [br for br in doc.element.body.iter(qn("w:br")) if br.get(qn("w:type")) == "page"]
    assert len(doc.inline_shapes) == len(sample_steps)


def test_captions_and_title(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    headings = [p.text for p in doc.paragraphs if p.style.name.startswith(("Heading", "Title"))]
    assert headings[0] == "Checkout flow"
    assert "Step 1: Open the login page" in headings
    assert "Step 2: Scroll the results" in headings
    assert "Step 3" in headings  # no caption -> just the number


def test_info_table(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    cells = {r.cells[0].text: r.cells[1].text for r in doc.tables[0].rows}
    assert cells["Tester"] == "Sam Tester"
    assert cells["Environment"] == "Chrome / Staging"
    assert cells["Steps"] == "3"


def test_header_and_footer(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    sec = doc.sections[0]
    assert sec.header.paragraphs[0].text == "ACME QA"
    footer_xml = sec.footer._element.xml
    assert "Internal use" in sec.footer.paragraphs[0].text
    assert "PAGE" in footer_xml and "NUMPAGES" in footer_xml


def test_header_defaults_to_title(tmp_path, sample_steps, settings):
    settings.header_text = ""
    doc = _build(tmp_path, sample_steps, settings)
    assert doc.sections[0].header.paragraphs[0].text == "Checkout flow"


def test_watermark_on(tmp_path, sample_steps, settings):
    settings.watermark_on = True
    xml = _build(tmp_path, sample_steps, settings).sections[0].header._element.xml
    assert "PowerPlusWaterMarkObject" in xml
    assert 'string="WMTEST"' in xml


def test_watermark_off(tmp_path, sample_steps, settings):
    settings.watermark_on = False
    xml = _build(tmp_path, sample_steps, settings).sections[0].header._element.xml
    assert "PowerPlusWaterMarkObject" not in xml
    assert "WMTEST" not in xml


def test_watermark_text_is_escaped(tmp_path, sample_steps, settings):
    settings.watermark_on = True
    settings.watermark_text = 'A&B "<x>"'
    xml = _build(tmp_path, sample_steps, settings).sections[0].header._element.xml
    assert "PowerPlusWaterMarkObject" in xml  # file is still valid XML


def test_tall_image_fits_on_page(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    sec = doc.sections[0]
    usable_h = sec.page_height - sec.top_margin - sec.bottom_margin
    for shape in doc.inline_shapes:
        assert shape.height < usable_h
        assert shape.width <= sec.page_width - sec.left_margin - sec.right_margin
