"""HTML export: one self-contained page with every screenshot embedded."""

import re

from snapdoc.export import export, export_html, templates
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


def test_logo_embedded_as_data_uri(tmp_path, sample_steps, settings, make_png):
    settings.logo_path = make_png("logo.png", size=(200, 100), label="Logo")
    page = _build(tmp_path, sample_steps, settings)
    assert len(re.findall(r'<img class="logo" src="data:image/png;base64,', page)) == 1
    assert page.index('class="logo"') < page.index("<h1>")  # at the top
    assert "http://" not in page and "https://" not in page


def test_contents_links_match_sections(tmp_path, sample_steps, settings):
    settings.table_of_contents = True
    page = _build(tmp_path, sample_steps, settings)
    assert page.count("<nav") == 1
    links = re.findall(r'<a href="#(step-\d+)">', page)
    assert links == ["step-1", "step-2", "step-3"]
    for target in links:
        assert f'<section class="step" id="{target}">' in page


def test_contents_escapes_caption(tmp_path, sample_steps, settings):
    settings.table_of_contents = True
    sample_steps[0].caption = "<script>alert(1)</script>"
    page = _build(tmp_path, sample_steps, settings)
    assert "<script>" not in page
    nav = page[page.index("<nav") : page.index("</nav>")]
    assert "&lt;script&gt;" in nav


def test_no_contents_without_steps(tmp_path, settings):
    settings.table_of_contents = True
    assert "<nav" not in _build(tmp_path, [], settings)


def test_missing_logo_still_exports(tmp_path, sample_steps, settings):
    settings.logo_path = str(tmp_path / "nope.png")
    page = _build(tmp_path, sample_steps, settings)
    assert 'class="logo" src' not in page
    assert "Step 1" in page


def test_cover_and_pairs_ignored(tmp_path, sample_steps, settings):
    plain = _build(tmp_path, sample_steps, settings)
    settings.cover_page = True
    settings.steps_per_page = 2
    assert _build(tmp_path, sample_steps, settings) == plain


def _section(page, i):
    """The HTML of one step's section, with the embedded picture's data left out."""
    section = re.search(rf'<section class="step" id="step-{i}">.*?</section>', page, re.S).group(0)
    return re.sub(r"base64,[^\"]+", "base64,", section)


def test_step_status_and_notes(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"status": "fail", "expected": "Login works", "actual": "Error 500"}
    section = _section(_build(tmp_path, sample_steps, settings), 1)
    colour = templates.get(settings.template).status_fail
    wanted = [
        "<h2>",
        f'<strong style="color:{colour}">FAIL</strong>',
        "<strong>Expected:</strong> Login works",
        "<strong>Actual:</strong> Error 500",
        "Captured ",
        "<img ",
    ]
    positions = [section.index(text) for text in wanted]
    assert positions == sorted(positions)  # same order as Word and PDF


def test_no_status_step_unchanged(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"status": "unknown", "expected": "  ", "actual": ""}
    page = _build(tmp_path, sample_steps, settings)
    assert _section(page, 1) == (
        '<section class="step" id="step-1"><h2>Step 1: Open the login page</h2>\n'
        '<p class="meta">Captured 2026-01-01 10:00:00</p>\n'
        '<img src="data:image/png;base64," alt="Step 1: Open the login page"></section>'
    )


def test_multiline_note(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"actual": "first line\r\nsecond line\nthird line"}
    section = _section(_build(tmp_path, sample_steps, settings), 1)
    assert "first line<br>second line<br>third line" in section


def test_note_is_escaped(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"expected": "<script>alert(1)</script>", "actual": "A & <b>B</b>"}
    page = _build(tmp_path, sample_steps, settings)
    assert "<script>" not in page and "<b>B" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page
    assert "A &amp; &lt;b&gt;B&lt;/b&gt;" in page
