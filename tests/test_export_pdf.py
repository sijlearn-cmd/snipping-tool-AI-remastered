"""PDF export: open the generated file with pypdf and check its contents."""

import re

import pytest
from pypdf import PdfReader
from reportlab.pdfbase.pdfmetrics import stringWidth

from snapdoc.export import export, export_pdf
from snapdoc.export.common import resolve_template, status_lines_height_in
from snapdoc.model import Step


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


def _logo(tmp_path, size=(200, 100), name="logo.png"):
    from PIL import Image

    path = tmp_path / name
    Image.new("RGB", size, (200, 30, 30)).save(path)
    return str(path)


def _image_count(page):
    return len(page.images)


def test_logo_drawn_on_each_page(tmp_path, sample_steps, settings):
    settings.logo_path = _logo(tmp_path)
    pdf = _build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 1 + len(sample_steps)
    assert _image_count(pdf.pages[0]) == 1  # logo only
    for page in pdf.pages[1:]:
        assert _image_count(page) == 2  # logo + screenshot


def test_cover_page_has_no_footer_text(tmp_path, sample_steps, settings):
    settings.logo_path = _logo(tmp_path)
    settings.cover_page = True
    pdf = _build(tmp_path, sample_steps, settings)
    cover = pdf.pages[0].extract_text()
    assert "Checkout flow" in cover
    assert "ACME QA" not in cover and "Internal use" not in cover and "Page 1 of" not in cover
    assert _image_count(pdf.pages[0]) == 1
    assert "Step 1: Open the login page" in pdf.pages[1].extract_text()
    assert "Page 2 of" in pdf.pages[1].extract_text()  # the cover counts as page 1


def test_no_cover_no_logo_page_count_unchanged(tmp_path, sample_steps, settings):
    settings.cover_page = False
    pdf = _build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 1 + len(sample_steps)
    assert _image_count(pdf.pages[0]) == 0


def test_missing_logo_still_exports(tmp_path, sample_steps, settings):
    settings.logo_path = str(tmp_path / "nope.png")
    assert len(_build(tmp_path, sample_steps, settings).pages) == 1 + len(sample_steps)
    bad = tmp_path / "bad.png"
    bad.write_text("not an image")
    settings.logo_path = str(bad)
    settings.cover_page = True
    pdf = _build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 1 + len(sample_steps)
    assert _image_count(pdf.pages[0]) == 0


def test_wide_logo_capped(tmp_path, sample_steps, settings):
    settings.logo_path = _logo(tmp_path, size=(3000, 100))
    pdf = _build(tmp_path, sample_steps, settings)
    page = pdf.pages[1]
    assert _image_count(page) == 2
    drawn = []

    def grab(op, args, cm, tm):
        if op == b"Do":
            drawn.append(tuple(cm))

    page.extract_text(visitor_operand_before=grab)
    width_pt, _, _, height_pt = drawn[-1][:4]  # the header logo is drawn last, after the page content
    assert width_pt < 6.5 * 72 - 20  # capped: leaves room for the header text on the right
    assert width_pt / height_pt == pytest.approx(30, rel=0.05)  # shape kept


def _steps(make_png, n, size=(1600, 900)):
    return [Step(make_png(f"p{i}.png", size=size), f"Do {i + 1}", "2026-01-01 10:00:00") for i in range(n)]


def test_two_per_page_page_count(tmp_path, make_png, settings):
    settings.steps_per_page = 2
    pdf = _build(tmp_path, _steps(make_png, 4), settings)
    assert len(pdf.pages) == 1 + 2
    text = pdf.pages[1].extract_text()
    assert "Step 1: Do 1" in text and "Step 2: Do 2" in text


def test_two_per_page_odd_count(tmp_path, make_png, settings):
    settings.steps_per_page = 2
    pdf = _build(tmp_path, _steps(make_png, 5), settings)
    assert len(pdf.pages) == 1 + 3
    last = pdf.pages[3].extract_text()
    assert "Step 5: Do 5" in last and "Step 4" not in last


def test_two_per_page_tall_image_fits(tmp_path, make_png, settings):
    settings.steps_per_page = 2
    steps = _steps(make_png, 2, size=(400, 4000))
    pdf = _build(tmp_path, steps, settings)
    assert len(pdf.pages) == 1 + 1


def test_two_per_page_with_notes_fits(tmp_path, make_png, settings):
    settings.steps_per_page = 2
    steps = _steps(make_png, 2, size=(400, 4000))
    for st in steps:
        st.extra.update(status="fail", expected="Form shows", actual="Error shown")
    pdf = _build(tmp_path, steps, settings)
    assert len(pdf.pages) == 1 + 1


def test_one_per_page_unchanged(tmp_path, make_png, settings):
    settings.steps_per_page = 1
    pdf = _build(tmp_path, _steps(make_png, 4), settings)
    assert len(pdf.pages) == 1 + 4


def _toc_build(tmp_path, steps, settings):
    settings.table_of_contents = True
    return _build(tmp_path, steps, settings)


def _titles(items):
    out = []
    for it in items:
        out += [it.title] if not isinstance(it, list) else _titles(it)
    return out


def _toc_page(text, heading):
    """The page number of a contents entry. pypdf extracts each right-aligned number just
    before its heading text (newer pypdf adds no space or newline between them), so we read the
    digits that come right before the heading."""
    m = re.search(r"(\d+)\s*" + re.escape(heading), text)
    assert m, heading
    return int(m.group(1))


def test_contents_page_lists_steps_with_pages(tmp_path, sample_steps, settings):
    pdf = _toc_build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 2 + len(sample_steps)  # cover + contents + steps
    text = pdf.pages[1].extract_text()
    assert "Contents" in text
    for n in (1, 2, 3):
        step_page = n + 2  # steps start on page 3
        assert f"Step {n}" in pdf.pages[step_page - 1].extract_text()
        assert _toc_page(text, f"Step {n}") == step_page
    assert "Page 2 of 5" in text


def test_outline_has_one_bookmark_per_step(tmp_path, sample_steps, settings):
    pdf = _toc_build(tmp_path, sample_steps, settings)
    marks = pdf.outline
    assert len(marks) == len(sample_steps)
    for n, mark in enumerate(marks, 1):
        assert mark.title.startswith(f"Step {n}")
        assert pdf.get_destination_page_number(mark) == n + 1  # zero-based page index


def test_long_contents_page_numbers_correct(tmp_path, sample_steps, settings):
    steps = [Step(sample_steps[0].image_path, caption=f"Check number {i}") for i in range(1, 61)]
    pdf = _toc_build(tmp_path, steps, settings)
    total = len(pdf.pages)
    assert total == 63  # cover + 2 contents pages + 60 steps
    text = pdf.pages[1].extract_text() + pdf.pages[2].extract_text()
    assert _toc_page(text, "Step 60: Check number 60") == total
    assert _toc_page(text, "Step 1: Check number 1") == 4
    assert "Step 60" in pdf.pages[62].extract_text()
    assert f"Page {total} of {total}" in pdf.pages[-1].extract_text()


def test_contents_escapes_caption(tmp_path, sample_steps, settings):
    sample_steps[0].caption = "Fish & <chips>"
    pdf = _toc_build(tmp_path, sample_steps, settings)
    assert "Step 1: Fish & <chips>" in pdf.pages[1].extract_text()
    assert "Fish & <chips>" in _titles(pdf.outline)[0]


def test_no_contents_without_steps(tmp_path, settings):
    pdf = _toc_build(tmp_path, [], settings)
    assert len(pdf.pages) == 1
    assert "Contents" not in pdf.pages[0].extract_text()


def test_contents_off_unchanged(tmp_path, sample_steps, settings):
    settings.table_of_contents = False
    pdf = _build(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 1 + len(sample_steps)
    assert "Contents" not in pdf.pages[1].extract_text()
    assert f"Page {len(pdf.pages)} of {len(pdf.pages)}" in pdf.pages[-1].extract_text()


# --- long Expected / Actual notes (card 121) ---------------------------------------
LONG_NOTE = " ".join(f"w{i:04d}" for i in range(834))  # about 5,000 characters
SHORT_LINES = "\n".join(f"line{i:02d}" for i in range(60))


def _noted(make_png, settings, per_page, note, size=(1600, 900)):
    settings.steps_per_page = per_page
    steps = _steps(make_png, 2, size=size)
    steps[0].extra.update(status="fail", actual=note)
    return steps


def _pictures(pdf):
    """(width, height) in inches of every drawn picture, signed as in its drawing matrix."""
    drawn = []

    def grab(op, args, cm, tm):
        if op == b"Do":
            drawn.append((cm[0] / 72, cm[3] / 72))

    for page in pdf.pages:
        page.extract_text(visitor_operand_before=grab)
    return drawn


def _assert_readable(path, per_page):
    """Both pictures are upright, at least the smallest readable height, on the page, over no text."""
    min_h = 2.5 if per_page == 1 else 1.25
    pictures = _pictures(PdfReader(str(path)))
    assert len(pictures) == 2
    for width, height in pictures:
        assert width > 0 and height >= min_h
    for page in PdfReader(str(path)).pages:
        boxes, baselines = _layout(page)
        for bottom, top in boxes:
            assert bottom >= 0 and top <= float(page.mediabox.height)
            # pictures sit between lines of text, so no line (about 7 pt tall) may share their height
            assert not [y for y in baselines if y + 7 > bottom and y < top]


def _layout(page):
    """(bottom, top) of each picture and the baseline of each piece of text, in points."""
    boxes, baselines = [], []

    def grab(op, args, cm, tm):
        if op == b"Do":
            boxes.append((cm[5], cm[5] + cm[3]))
        elif op in (b"Tj", b"TJ"):
            baselines.append(tm[4] * cm[1] + tm[5] * cm[3] + cm[5])

    page.extract_text(visitor_operand_before=grab)
    return boxes, baselines


def _all_text(pdf):
    return "\n".join(p.extract_text() for p in pdf.pages)


@pytest.mark.parametrize("per_page", [1, 2])
def test_long_note_exports_in_full(tmp_path, make_png, settings, per_page):
    pdf = _build(tmp_path, _noted(make_png, settings, per_page, LONG_NOTE), settings)
    text = _all_text(pdf)
    assert not [w for w in LONG_NOTE.split() if w not in text]


@pytest.mark.parametrize("per_page", [1, 2])
def test_long_note_image_is_readable(tmp_path, make_png, settings, per_page):
    _build(tmp_path, _noted(make_png, settings, per_page, LONG_NOTE), settings)
    _assert_readable(tmp_path / "report.pdf", per_page)


@pytest.mark.parametrize("per_page", [1, 2])
def test_long_note_image_not_flipped(tmp_path, make_png, settings, per_page):
    pdf = _build(tmp_path, _noted(make_png, settings, per_page, LONG_NOTE), settings)
    assert all(width > 0 and height > 0 for width, height in _pictures(pdf))


@pytest.mark.parametrize("per_page", [1, 2])
def test_many_short_lines_note(tmp_path, make_png, settings, per_page):
    steps = _noted(make_png, settings, per_page, SHORT_LINES)
    assert status_lines_height_in(steps[0]) >= 0.3 * 60  # line breaks count, not only characters
    pdf = _build(tmp_path, steps, settings)
    lines = _all_text(pdf).splitlines()
    assert all(f"line{i:02d}" in lines for i in range(1, 60))  # each on its own line, as typed
    _assert_readable(tmp_path / "report.pdf", per_page)


@pytest.mark.parametrize(("per_page", "height"), [(1, 6.6), (2, 1.875)])
def test_short_notes_layout_unchanged(tmp_path, make_png, settings, per_page, height):
    """Regression guard: the sizes and page count below are what 0.3.0 produces."""
    settings.steps_per_page = per_page
    steps = _steps(make_png, 2, size=(400, 4000))
    for st in steps:
        st.extra.update(status="fail", expected="E " * 50, actual="A " * 50)
    pdf = _build(tmp_path, steps, settings)
    assert len(pdf.pages) == (3 if per_page == 1 else 2)
    assert [h for _, h in _pictures(pdf)] == pytest.approx([height, height], abs=0.01)


# --- same layout, other colours (card 132) -----------------------------------------
GREEN, RED = (30, 140, 60), (200, 35, 35)


def _bar_steps(tmp_path, colours, palette_png=False):
    """One step per colour: a white 800 x 500 screenshot with one bar. No text (it hides the bug)."""
    from PIL import Image, ImageDraw

    steps = []
    for i, colour in enumerate(colours):
        img = Image.new("RGB", (800, 500), "white")
        ImageDraw.Draw(img).rectangle((100, 200, 700, 300), fill=colour)
        if palette_png:
            img = img.quantize(2, dither=Image.Dither.NONE)
        path = tmp_path / f"bar{i}.png"
        img.save(path)
        steps.append(Step(str(path), f"Do {i + 1}", "2026-01-01 10:00:00"))
    return steps


def _picture(page):
    """(object number, stored XObject) of the one picture on a page.

    pypdf's `page.images` reads these 2-colour pictures as plain white, so tests look at the objects.
    """
    xobjects = page["/Resources"]["/XObject"]
    (name,) = xobjects.keys()
    return xobjects.raw_get(name).idnum, xobjects[name]


@pytest.mark.parametrize(
    ("quality", "palette_png"),
    [("standard", False), ("compact", False), ("high", False), ("original", False), ("original", True)],
    ids=["standard", "compact", "high", "original", "original-palette-png"],
)
def test_same_layout_different_colours(tmp_path, settings, quality, palette_png):
    settings.image_quality = quality
    pdf = _build(tmp_path, _bar_steps(tmp_path, [GREEN, RED], palette_png), settings)
    ids = []
    for page, colour in zip(pdf.pages[1:], [GREEN, RED], strict=True):
        idnum, image = _picture(page)
        ids.append(idnum)
        space = image["/ColorSpace"]
        if isinstance(space, list):  # indexed: the colours are in the palette
            stored = space[3].original_bytes
        else:
            stored = image.get_data()
        assert bytes(colour) in {stored[i : i + 3] for i in range(0, len(stored), 3)}
    assert ids[0] != ids[1]


@pytest.mark.parametrize("quality", ["standard", "original"])
def test_same_picture_stored_once(tmp_path, settings, quality):
    settings.image_quality = quality
    pdf = _build(tmp_path, _bar_steps(tmp_path, [GREEN, GREEN]), settings)
    assert _picture(pdf.pages[1])[0] == _picture(pdf.pages[2])[0]


LONG_TEXT = "Very long project title for the checkout and payment regression round " * 4


def _decoded(page, font_key, raw):
    """The text of one drawn string, read through its font's table from codes to letters."""
    font = page["/Resources"]["/Font"][font_key]
    if "/ToUnicode" not in font:
        return raw.decode("cp1252")
    table = re.findall(r"^<(\w\w)> <(\w{4})>$", font["/ToUnicode"].get_data().decode("latin-1"), re.M)
    letters = {int(code, 16): chr(int(letter, 16)) for code, letter in table}
    return "".join(letters[code] for code in raw)


def _band_text(page, settings, band):
    """(text, left, right) of each string in the top ("header") or bottom ("footer") margin, in points."""
    t = resolve_template(settings, None)
    margin_top = t.margin_top_in * 72
    page_h = float(page.mediabox.height)
    found, font_key = [], ""

    def grab(op, args, cm, tm):
        nonlocal font_key
        if op == b"Tf":
            font_key = str(args[0])
        if op != b"Tj":
            return
        x, y = tm[4] * cm[0] + cm[4], tm[5] * cm[3] + cm[5]
        if (y > page_h - margin_top) if band == "header" else (y < margin_top):
            text = _decoded(page, font_key, args[0].original_bytes)
            found.append((text, x, x + stringWidth(text, t.font_pdf, 8.5)))

    page.extract_text(visitor_operand_before=grab)
    return found


def _side_margins(page, settings):
    """Left and right edge of the text area, in points."""
    margin = resolve_template(settings, None).margin_side_in * 72
    return margin, float(page.mediabox.width) - margin


def _logo_edges(page):
    """(left, right) of the header logo, which is the last picture drawn on the page."""
    drawn = []

    def grab(op, args, cm, tm):
        if op == b"Do":
            drawn.append((cm[4], cm[4] + cm[0]))

    page.extract_text(visitor_operand_before=grab)
    return drawn[-1]


@pytest.mark.parametrize("field", ["header_text", "title"])
def test_long_header_fits(tmp_path, sample_steps, settings, field):
    settings.header_text = ""
    setattr(settings, field, LONG_TEXT)
    pdf = _build(tmp_path, sample_steps, settings)
    for page in pdf.pages[1:]:
        left, right = _side_margins(page, settings)
        [(text, x0, x1)] = _band_text(page, settings, "header")
        assert x0 >= left - 0.01 and x1 <= right + 0.01
        assert text.endswith("…") and LONG_TEXT.startswith(text[:-1])
        assert x1 - x0 > (right - left) * 0.9  # only as short as it has to be


@pytest.mark.parametrize("numbers", [True, False])
def test_long_footer_keeps_page_number(tmp_path, sample_steps, settings, numbers):
    settings.footer_text = LONG_TEXT
    settings.page_numbers = numbers
    pdf = _build(tmp_path, sample_steps, settings)
    total = len(pdf.pages)
    for n, page in enumerate(pdf.pages[1:], 2):
        left, right = _side_margins(page, settings)
        [(text, x0, x1)] = _band_text(page, settings, "footer")
        assert x0 >= left - 0.01 and x1 <= right + 0.01
        cut = text.removesuffix(f"    |    Page {n} of {total}") if numbers else text
        assert (cut != text) is numbers  # the page number is there, in full
        assert cut.endswith("…") and LONG_TEXT.startswith(cut[:-1])


@pytest.mark.parametrize("size", [(200, 100), (3000, 100)])
def test_long_header_clear_of_logo(tmp_path, sample_steps, settings, size):
    settings.logo_path = _logo(tmp_path, size=size)
    settings.header_text = LONG_TEXT
    pdf = _build(tmp_path, sample_steps, settings)
    for page in pdf.pages[1:]:
        left, right = _side_margins(page, settings)
        [(text, x0, x1)] = _band_text(page, settings, "header")
        logo_left, logo_right = _logo_edges(page)
        assert logo_left >= left - 0.01
        assert logo_right < x0 and x1 <= right + 0.01
        assert logo_right - logo_left >= 0.5 * 72  # the logo is not squeezed away
        assert text.endswith("…")


def test_short_header_footer_unchanged(tmp_path, sample_steps, settings):
    settings.logo_path = _logo(tmp_path)
    pdf = _build(tmp_path, sample_steps, settings)
    t = resolve_template(settings, None)
    for n, page in enumerate(pdf.pages[1:], 2):
        left, right = _side_margins(page, settings)
        [(header, _, header_right)] = _band_text(page, settings, "header")
        assert header == "ACME QA" and header_right == pytest.approx(right, abs=0.01)
        [(footer, x0, x1)] = _band_text(page, settings, "footer")
        assert footer == f"Internal use    |    Page {n} of {len(pdf.pages)}"
        assert (x0 + x1) / 2 == pytest.approx(float(page.mediabox.width) / 2, abs=0.01)
        logo_left, logo_right = _logo_edges(page)
        assert logo_left == pytest.approx(left, abs=0.01)
        assert logo_right - logo_left == pytest.approx(2 * t.logo_height_in * 72, abs=0.1)


# --- any language: header, logo and watermark (card 133) ----------------------------
LONG_NEPALI = "नेपाली परीक्षण राष्ट्रिय कार्यक्रम " * 8


def _drawn_strings(page):
    """(x, y, how far it runs right, how far it runs up) in points, for each string drawn in a big font."""
    found, size = [], 0.0

    def grab(op, args, cm, tm):
        nonlocal size
        if op == b"Tf":
            size = float(args[1])
        elif op in (b"Tj", b"TJ"):
            x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
            y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
            found.append((x, y, cm[0] * size, cm[1] * size, size))

    page.extract_text(visitor_operand_before=grab)
    return found


@pytest.mark.parametrize("text", [LONG_NEPALI, "中文测试报告" * 20, "Zażółć gęślą jaźń " * 10])
def test_long_header_any_language_clear_of_logo(tmp_path, sample_steps, settings, text):
    settings.logo_path = _logo(tmp_path)
    settings.header_text = text
    settings.footer_text = text
    pdf = _build(tmp_path, sample_steps, settings)
    page = pdf.pages[1]
    left, right = _side_margins(page, settings)
    _, logo_right = _logo_edges(page)
    top = float(page.mediabox.height) - resolve_template(settings, None).margin_top_in * 72
    header = [s for s in _drawn_strings(page) if s[1] > top]
    footer = [s for s in _drawn_strings(page) if s[1] < 60]
    assert header and footer
    assert len({round(y, 1) for _, y, *_ in header}) == 1  # one line
    assert logo_right < min(x for x, *_ in header) < logo_right + 40  # as long as it can be
    assert min(x for x, *_ in footer) >= left - 0.01
    assert max(x for x, *_ in header + footer) <= right + 0.01


@pytest.mark.parametrize("template_id", ["standard", "landscape"])
@pytest.mark.parametrize(
    "text",
    ["CONFIDENTIAL – INTERNAL USE ONLY – DO NOT SHARE", "MMMMMMMMMMMMMM", LONG_NEPALI, "中文测试报告" * 5],
    ids=["latin", "wide-word", "nepali", "chinese"],
)
def test_wide_watermark_is_one_line_inside_the_page(tmp_path, settings, text, template_id):
    settings.watermark_on = True
    settings.watermark_text = text
    settings.template = template_id
    page = _build(tmp_path, [], settings).pages[0]
    big = [s for s in _drawn_strings(page) if s[3] > 0]  # turned text = the watermark
    assert big
    assert len({round(y - x, 0) for x, y, *_ in big}) == 1  # all on one 45 degree line
    from snapdoc.export.pdf_fonts import ReportFonts

    x, y, _, up, size = big[0]
    along = up / size * ReportFonts("NotoSans").width(" ".join(text.split()), size, bold=True)
    above, below = 0.95 * up, 0.3 * up  # how far letters reach over and under their line
    width, height = float(page.mediabox.width), float(page.mediabox.height)
    assert x - above >= 10 and y - below >= 10
    assert x + along + below <= width - 10 and y + along + above <= height - 10
    assert along > min(width, height) * 0.75  # shrunk only as much as it has to be


def test_short_watermark_keeps_its_size(tmp_path, settings):
    settings.watermark_on = True
    page = _build(tmp_path, [], settings).pages[0]
    assert [size for _, _, _, up, size in _drawn_strings(page) if up > 0] == [80]
