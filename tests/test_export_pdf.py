"""PDF export: open the generated file with pypdf and check its contents."""

from pypdf import PdfReader

from snapdoc.export import export, export_pdf


def _build(tmp_path, steps, settings):
    out = tmp_path / "report.pdf"
    export_pdf(steps, settings, str(out))
    return PdfReader(str(out))


def test_page_count(tmp_path, sample_steps, settings):
    pdf = _build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 1 + len(sample_steps)  # cover + one page per step


def test_captions(tmp_path, sample_steps, settings):
    pdf = _build(tmp_path, sample_steps, settings)
    assert "Checkout flow" in pdf.pages[0].extract_text()
    assert "Step 1: Open the login page" in pdf.pages[1].extract_text()
    assert "Step 2: Scroll the results" in pdf.pages[2].extract_text()
    assert "Step 3" in pdf.pages[3].extract_text()


def test_header_footer_and_page_numbers(tmp_path, sample_steps, settings):
    pdf = _build(tmp_path, sample_steps, settings)
    total = len(pdf.pages)
    for n, page in enumerate(pdf.pages, 1):
        text = page.extract_text()
        assert "ACME QA" in text
        assert "Internal use" in text
        assert f"Page {n} of {total}" in text


def test_no_page_numbers(tmp_path, sample_steps, settings):
    settings.page_numbers = False
    pdf = _build(tmp_path, sample_steps, settings)
    assert "Page 1 of" not in pdf.pages[0].extract_text()


def test_watermark_on(tmp_path, sample_steps, settings):
    settings.watermark_on = True
    pdf = _build(tmp_path, sample_steps, settings)
    assert all("WMTEST" in p.extract_text() for p in pdf.pages)


def test_watermark_off(tmp_path, sample_steps, settings):
    settings.watermark_on = False
    pdf = _build(tmp_path, sample_steps, settings)
    assert not any("WMTEST" in p.extract_text() for p in pdf.pages)


def test_images_embedded_at_full_resolution(tmp_path, sample_steps, settings):
    pdf = _build(tmp_path, sample_steps, settings)
    img = pdf.pages[1].images[0].image
    assert img.size == (1600, 900)  # not downscaled


def test_special_characters_in_text(tmp_path, sample_steps, settings):
    settings.title = "A & B <test>"
    sample_steps[0].caption = "Click <OK> & wait"
    pdf = _build(tmp_path, sample_steps, settings)
    assert "A & B <test>" in pdf.pages[0].extract_text()


def test_export_dispatch_rejects_unknown_format(tmp_path, sample_steps, settings):
    import pytest

    with pytest.raises(ValueError):
        export("odt", sample_steps, settings, str(tmp_path / "x.odt"))


def test_annotations_appear_in_export_but_not_in_original(tmp_path, sample_steps, settings):
    from snapdoc.imaging import Box

    sample_steps[0].annotations = [Box(0, 0, 400, 300, color="#FF0000", width=20)]
    pdf = _build(tmp_path, sample_steps, settings)
    embedded = pdf.pages[1].images[0].image.convert("RGB")
    assert embedded.getpixel((5, 150))[0] > 200 and embedded.getpixel((5, 150))[1] < 80  # red box edge
    from PIL import Image

    with Image.open(sample_steps[0].image_path) as orig:
        assert orig.convert("RGB").getpixel((5, 150)) != embedded.getpixel((5, 150))


def test_step_status_notes_and_summary(tmp_path, sample_steps, settings):
    sample_steps[0].extra.update(status="pass", expected="Login form shows", actual="It shows")
    sample_steps[1].extra.update(status="fail")
    sample_steps[2].extra.update(status="blocked")
    settings.test_case_id = "TC-104"
    pdf = _build(tmp_path, sample_steps, settings)
    cover = pdf.pages[0].extract_text()
    assert "1 passed, 1 failed, 1 blocked" in cover
    assert "TC-104" in cover
    page1 = pdf.pages[1].extract_text()
    assert "PASS" in page1
    assert "Expected: Login form shows" in page1
    assert "Actual: It shows" in page1
    assert "FAIL" in pdf.pages[2].extract_text()
    assert "BLOCKED" in pdf.pages[3].extract_text()
    assert len(pdf.pages) == 1 + len(sample_steps)  # extra lines don't push images onto new pages


def test_no_status_report_unchanged(tmp_path, sample_steps, settings):
    pdf = _build(tmp_path, sample_steps, settings)
    text = " ".join(p.extract_text() for p in pdf.pages)
    assert "Result" not in text and "PASS" not in text and "Expected:" not in text
