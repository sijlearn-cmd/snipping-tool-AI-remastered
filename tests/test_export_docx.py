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


def _with_statuses(steps):
    steps[0].extra.update(status="pass", expected="Login form shows", actual="It shows")
    steps[1].extra.update(status="fail")
    return steps


def test_step_status_and_notes(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, _with_statuses(sample_steps), settings)
    text = [p.text for p in doc.paragraphs]
    assert "PASS" in text and "FAIL" in text and "BLOCKED" not in text
    assert "Expected: Login form shows" in text
    assert "Actual: It shows" in text
    pass_run = next(p.runs[0] for p in doc.paragraphs if p.text == "PASS")
    assert str(pass_run.font.color.rgb) == "2E7D32"  # colour comes from the template


def test_result_summary_and_test_case_id(tmp_path, sample_steps, settings):
    settings.test_case_id = "TC-104"
    doc = _build(tmp_path, _with_statuses(sample_steps), settings)
    cells = {r.cells[0].text: r.cells[1].text for r in doc.tables[0].rows}
    assert cells["Result"] == "1 passed, 1 failed, 0 blocked"
    assert cells["Test case ID"] == "TC-104"


def test_no_status_report_unchanged(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    cells = {r.cells[0].text for r in doc.tables[0].rows}
    assert "Result" not in cells and "Test case ID" not in cells
    text = " ".join(p.text for p in doc.paragraphs)
    assert "PASS" not in text and "Expected:" not in text


def test_env_rows_present_by_default(tmp_path, sample_steps, settings, monkeypatch):
    monkeypatch.setattr("snapdoc.env_info.screen_description", lambda: "1 screen: 800x600")
    doc = _build(tmp_path, sample_steps, settings)
    cells = {r.cells[0].text: r.cells[1].text for r in doc.tables[0].rows}
    assert cells["Screens"] == "1 screen: 800x600"
    assert "Operating system" in cells and "SnapDoc" in cells


def test_env_rows_absent_when_unticked(tmp_path, sample_steps, settings):
    settings.include_env_info = False
    doc = _build(tmp_path, sample_steps, settings)
    cells = {r.cells[0].text for r in doc.tables[0].rows}
    assert not cells & {"Operating system", "Screens", "SnapDoc"}


def test_old_settings_default_to_env_info():
    from snapdoc.model import ReportSettings

    assert ReportSettings.from_dict({"title": "Old"}).include_env_info is True


# --- logo and cover page (card 29) ---------------------------------------------------
def _logo_settings(settings, logo):
    settings.logo_path = str(logo)
    return settings


def _header_pictures(doc):
    return doc.sections[0].header._element.findall(".//" + qn("w:drawing"))


def test_logo_in_header(tmp_path, sample_steps, settings, make_png):
    logo = make_png("logo.png", size=(400, 200))
    doc = _build(tmp_path, sample_steps, _logo_settings(settings, logo))
    header = doc.sections[0].header
    assert len(_header_pictures(doc)) == 1
    shape = header.paragraphs[0].runs[0].element.findall(".//" + qn("wp:extent"))[0]
    assert int(shape.get("cy")) == int(0.5 * 914400)  # template logo_height_in
    assert header.paragraphs[0].text.strip() == "ACME QA"
    assert header.paragraphs[0].text.startswith("\t")  # picture first, text pushed right by a tab
    assert len(doc.inline_shapes) == len(sample_steps)  # logo is not a body picture


def test_cover_page_has_no_header(tmp_path, sample_steps, settings, make_png):
    logo = make_png("logo.png", size=(400, 200))
    settings.cover_page = True
    doc = _build(tmp_path, sample_steps, _logo_settings(settings, logo))
    sec = doc.sections[0]
    assert sec.different_first_page_header_footer
    assert not sec.first_page_header.paragraphs[0].text
    assert not sec.first_page_footer.paragraphs[0].text
    assert not sec.first_page_header._element.findall(".//" + qn("w:drawing"))
    assert sec.header.paragraphs[0].text.strip() == "ACME QA"  # later pages keep the header
    # cover logo sits in the body at cover_logo_height_in, before the title
    first = doc.paragraphs[0]
    ext = first.runs[0].element.findall(".//" + qn("wp:extent"))[0]
    assert int(ext.get("cy")) == int(1.2 * 914400)
    assert doc.paragraphs[1].text == "Checkout flow"
    starts = [p for p in doc.paragraphs if p.paragraph_format.page_break_before]
    assert len(starts) == len(sample_steps)  # step 1 still starts a new page (page 2)


def test_no_cover_no_logo_unchanged(tmp_path, sample_steps, settings):
    doc = _build(tmp_path, sample_steps, settings)
    sec = doc.sections[0]
    assert not sec.different_first_page_header_footer
    assert not _header_pictures(doc)
    assert sec.header.paragraphs[0].text == "ACME QA"
    assert doc.paragraphs[0].text == "Checkout flow"  # title is the first thing on the page


def test_missing_logo_still_exports(tmp_path, sample_steps, settings):
    settings.cover_page = True
    bad = tmp_path / "notes.txt"
    bad.write_text("not an image")
    for path in (tmp_path / "nope.png", bad):
        doc = _build(tmp_path, sample_steps, _logo_settings(settings, path))
        assert not _header_pictures(doc)
        assert len(doc.inline_shapes) == len(sample_steps)


def test_huge_logo_scaled_to_template_height(tmp_path, sample_steps, settings, make_png):
    logo = make_png("huge.png", size=(4000, 4000))
    doc = _build(tmp_path, sample_steps, _logo_settings(settings, logo))
    ext = doc.sections[0].header._element.findall(".//" + qn("wp:extent"))[0]
    assert int(ext.get("cy")) == int(0.5 * 914400)
    assert int(ext.get("cx")) == int(0.5 * 914400)
    assert (tmp_path / "report.docx").stat().st_size < 1_000_000  # logo embedded downscaled
