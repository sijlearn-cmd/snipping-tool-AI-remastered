"""PDF text in any language (card 133): font runs, shaped glyphs, bold, missing scripts, font files.

`drawn_text` reads the *drawn glyphs* back from the PDF, because text extracted from a shaped Nepali word is
unreliable. Each glyph becomes its outline, so it can be compared with what HarfBuzz picks from the font file.
"""

import hashlib
import logging
import re
import struct
from functools import cache

import pytest
import uharfbuzz as hb
from pypdf import PdfReader

from snapdoc import selftest
from snapdoc.export import export_pdf, pdf_fonts
from snapdoc.export.templates import STANDARD, from_dict
from snapdoc.model import Step

NEPALI_WORDS = ["नेपाली", "क्षेत्र", "श्रेष्ठ", "राष्ट्रिय", "कृष्ण", "विद्यार्थी", "हिन्दी", "कार्यक्रम", "त्रुटि"]  # ADR 0007
POLISH, CZECH, CHINESE = "Zażółć gęślą jaźń", "Příliš žluťoučký kůň", "中文测试报告"
KOREAN = "한국어"
MIXED = f"{POLISH} {CZECH} {' '.join(NEPALI_WORDS[:2])} {CHINESE}"
REGULAR, BOLD = "NotoSansDevanagari-Regular", "NotoSansDevanagari-Bold"


# --- reading glyphs back -------------------------------------------------------------
def _outline(font, gid):
    """A glyph's drawing commands: the same letter shape gives the same list, whatever its number."""
    path: list = []
    funcs = hb.DrawFuncs()
    funcs.set_move_to_func(lambda *a: path.append(("M", *a[:2])))
    funcs.set_line_to_func(lambda *a: path.append(("L", *a[:2])))
    funcs.set_quadratic_to_func(lambda *a: path.append(("Q", *a[:4])))
    funcs.set_close_path_func(lambda *a: path.append(("Z",)))
    font.draw_glyph(gid, funcs)
    return tuple(path)


@cache
def _font_file(name):
    return hb.Font(hb.Face(hb.Blob((pdf_fonts.FONT_DIR / f"{name}.ttf").read_bytes())))


def expected_glyphs(word, name=REGULAR):
    """The outlines HarfBuzz (the shaping library) picks for a word."""
    font = _font_file(name)
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [_outline(font, info.codepoint) for info in buf.glyph_infos]


def drawn_text(page):
    """[(font name, [outline of each glyph])] for each piece of text drawn on a page, in drawing order."""
    embedded = {}

    def load(font_dict):
        name = font_dict["/BaseFont"].lstrip("/").split("+")[-1]
        if "/FontDescriptor" not in font_dict:
            return name, None, ()  # a font built into PDF readers
        font = hb.Font(hb.Face(hb.Blob(font_dict["/FontDescriptor"]["/FontFile2"].get_data())))
        table = font.face.reference_table("cmap").data  # ReportLab writes one simple table: code -> glyph
        return name, font, struct.unpack(f">{(len(table) - 22) // 2}H", table[22:])

    found = []

    def grab(op, args, cm, tm):
        if op == b"Tf":
            key = str(args[0])
            if key not in embedded:
                embedded[key] = load(page["/Resources"]["/Font"][key])
            grab.font = embedded[key]
        elif op in (b"Tj", b"TJ"):
            parts = args[0] if op == b"TJ" else [args[0]]
            codes = b"".join(p.original_bytes for p in parts if hasattr(p, "original_bytes"))
            name, font, glyphs = grab.font
            outlines = [_outline(font, glyphs[c]) for c in codes] if font else list(codes)
            if found and found[-1][0] == name:
                found[-1][1].extend(outlines)
            else:
                found.append((name, outlines))

    page.extract_text(visitor_operand_before=grab)
    return found


def _contains(page, word, name):
    want = expected_glyphs(word, name)
    for font, got in drawn_text(page):
        if font == name and any(got[i : i + len(want)] == want for i in range(len(got))):
            return True
    return False


def _export(tmp_path, steps, settings, template=None):
    out = tmp_path / "report.pdf"
    export_pdf(steps, settings, str(out), template)
    return PdfReader(str(out))


def _everywhere(settings, steps, text):
    """Put `text` in every place a tester can type into."""
    settings.title = settings.description = settings.tester = text
    settings.header_text = settings.footer_text = settings.watermark_text = text
    settings.watermark_on = settings.table_of_contents = True
    steps[0].caption = text
    steps[0].extra.update(status="fail", expected=text, actual=text)


# --- run splitting --------------------------------------------------------------------
def test_text_is_split_by_font():
    fonts = pdf_fonts.ReportFonts("NotoSans")
    assert fonts.runs("Ola नेपाली 中文") == [
        ("NotoSans", "Ola "),
        ("NotoSansDevanagari", "नेपाली "),
        ("NotoSansSC", "中文"),
    ]
    assert fonts.runs(f"{POLISH} {CZECH}") == [("NotoSans", f"{POLISH} {CZECH}")]
    assert fonts.runs("Ola नेपाली", bold=True) == [
        ("NotoSans-Bold", "Ola "),
        ("NotoSansDevanagari-Bold", "नेपाली"),
    ]
    assert fonts.runs("") == []


def test_joiners_stay_with_their_word():
    """ZWJ/ZWNJ change how Nepali letters join, so they must reach the shaper in the same run."""
    fonts = pdf_fonts.ReportFonts("NotoSans")
    assert fonts.runs("क्\u200dष") == [("NotoSansDevanagari", "क्\u200dष")]
    assert fonts.runs("a\u200bb\x07") == [("NotoSans", "ab")]  # invisible characters print as nothing


def test_split_letters_are_joined():
    """macOS file names store "ó" as "o" + an accent; the finished letter is what the font draws best."""
    assert pdf_fonts.ReportFonts("NotoSans").runs("o\u0301") == [("NotoSans", "ó")]


def test_markup_escapes_and_breaks():
    fonts = pdf_fonts.ReportFonts("NotoSans")
    assert fonts.markup("a & <b>") == '<font name="NotoSans">a &amp; &lt;b&gt;</font>'
    assert fonts.markup("a\r\nb", breaks=True) == (
        '<font name="NotoSans">a</font><br/><font name="NotoSans">b</font>'
    )


@pytest.mark.parametrize(
    ("name", "bold"),
    [("Helvetica", "Helvetica-Bold"), ("Times-Roman", "Times-Bold"), ("Courier", "Courier-Bold")],
)
def test_builtin_fonts_are_filled_in(name, bold):
    fonts = pdf_fonts.ReportFonts(name)
    assert (fonts.regular, fonts.bold) == (name, bold)
    assert fonts.runs("Café ąb") == [(name, "Café "), ("NotoSans", "ą"), (name, "b")]
    assert fonts.runs("ą", bold=True) == [("NotoSans-Bold", "ą")]


def test_unknown_template_font_uses_the_default(caplog):
    with caplog.at_level(logging.WARNING):
        assert pdf_fonts.ReportFonts("Comic Sans").regular == "NotoSans"
    assert "Comic Sans" in caplog.text


def test_fit_never_cuts_inside_a_letter_group():
    fonts = pdf_fonts.ReportFonts("NotoSans")
    text = "क्षेत्र" * 20
    for width in range(20, 200, 7):
        cut = fonts.fit(text, 10, width)
        assert cut.endswith("…") and fonts.width(cut, 10) <= width
        rest = text[len(cut) - 1 :]
        assert rest[0] in "कत" and not cut[:-1].endswith("्")


# --- shaped glyphs --------------------------------------------------------------------
@pytest.mark.parametrize("word", NEPALI_WORDS)
def test_nepali_words_are_shaped(tmp_path, sample_steps, settings, word):
    sample_steps[0].extra["actual"] = word
    page = _export(tmp_path, sample_steps, settings).pages[1]
    assert _contains(page, word, REGULAR)


@pytest.mark.parametrize("word", NEPALI_WORDS[1:])  # the first has no joined letters, so it stays the same
def test_nepali_words_differ_without_shaping(tmp_path, sample_steps, settings, monkeypatch, word):
    """Proves the test above notices when shaping is off."""
    monkeypatch.setattr(pdf_fonts, "shapeFragWord", lambda word, *a, **k: word)
    sample_steps[0].extra["actual"] = word
    page = _export(tmp_path, sample_steps, settings).pages[1]
    assert not _contains(page, word, REGULAR)


@pytest.mark.parametrize("around", ["({})", "TC-1:{}", "{}2026", "中文{}中文"])
def test_nepali_joined_to_other_text_is_shaped(tmp_path, sample_steps, settings, around):
    """No space between two fonts: each part must be shaped with its own font."""
    sample_steps[0].extra["actual"] = around.format("क्षेत्र")
    page = _export(tmp_path, sample_steps, settings).pages[1]
    assert _contains(page, "क्षेत्र", REGULAR)


@pytest.mark.parametrize("font_pdf", ["NotoSans", "Helvetica", "Times-Roman"])
def test_every_place_has_the_right_glyphs(tmp_path, sample_steps, settings, font_pdf):
    _everywhere(settings, sample_steps, MIXED)
    template = from_dict({"id": "mine", "font_pdf": font_pdf})
    pdf = _export(tmp_path, sample_steps, settings, template)
    empty = _outline(_font_file("NotoSans-Regular"), 0)  # the "missing letter" box
    for page in pdf.pages:
        for name, outlines in drawn_text(page):
            assert name.startswith("NotoSans") or font_pdf.split("-")[0] in name
            assert empty not in outlines
    first, contents, step = pdf.pages[0], pdf.pages[1], pdf.pages[2]
    for word in NEPALI_WORDS[:2]:
        assert _contains(first, word, BOLD)  # title, watermark
        assert _contains(first, word, REGULAR)  # info table, description, header, footer
        assert _contains(contents, word, REGULAR)
        assert _contains(step, word, BOLD)  # step heading
        assert _contains(step, word, REGULAR)  # notes
    for page in (first, contents, step):
        text = page.extract_text()
        assert "gęślą" in text and "žluťoučký" in text and CHINESE in text


def test_builtin_font_is_kept(tmp_path, sample_steps, settings):
    pdf = _export(tmp_path, sample_steps, settings, from_dict({"id": "t", "font_pdf": "Times-Roman"}))
    names = {name for page in pdf.pages for name, _ in drawn_text(page)}
    assert names == {"Times-Roman", "Times-Bold"}


def test_bookmarks_keep_the_typed_text(tmp_path, sample_steps, settings):
    _everywhere(settings, sample_steps, MIXED)
    pdf = _export(tmp_path, sample_steps, settings)
    assert pdf.outline[0].title == f"Step 1: {MIXED}"


# --- bold -----------------------------------------------------------------------------
def test_bold_nepali_uses_the_bold_font(tmp_path, sample_steps, settings):
    sample_steps[0].caption = "क्षेत्र"
    page = _export(tmp_path, sample_steps, settings).pages[1]
    assert _contains(page, "क्षेत्र", BOLD)
    assert REGULAR not in {name for name, _ in drawn_text(page)}


# --- scripts no font has --------------------------------------------------------------
def test_unsupported_script_is_logged_without_the_text(tmp_path, sample_steps, settings, caplog):
    _everywhere(settings, sample_steps, f"Imię {KOREAN}")
    with caplog.at_level(logging.WARNING):
        pdf = _export(tmp_path, sample_steps, settings)
    assert len(pdf.pages) == 2 + len(sample_steps)
    box = expected_glyphs("□", "NotoSansSC-Regular")
    drawn = [g for name, out in drawn_text(pdf.pages[2]) if name == "NotoSansSC-Regular" for g in out]
    assert box[0] and drawn[:3] == box * 3  # one box per letter, so the reader sees that something is missing
    warnings = [r.getMessage() for r in caplog.records if "HANGUL" in r.getMessage()]
    assert len(warnings) == 1  # one per export, not one per letter
    assert not set(KOREAN) & set(caplog.text) and "Imię" not in caplog.text


def test_supported_text_logs_nothing(tmp_path, sample_steps, settings, caplog):
    _everywhere(settings, sample_steps, MIXED)
    with caplog.at_level(logging.WARNING):
        _export(tmp_path, sample_steps, settings)
    assert not caplog.records


# --- font files, self-test, packaging -------------------------------------------------
def test_font_files_match_their_source_note():
    note = (pdf_fonts.FONT_DIR / "SOURCES.md").read_text(encoding="utf-8")
    recorded = dict(re.findall(r"^\| (\S+\.ttf) \|.*`([0-9a-f]{64})` \|$", note, re.M))
    files = sorted(pdf_fonts.FONT_DIR.glob("*.ttf"))
    assert {p.name for p in files} == set(recorded) == set(pdf_fonts.FONT_FILES.values())
    assert len(files) == 5
    for path in files:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == recorded[path.name], path.name
        licence = path.with_name(f"{path.stem.split('-')[0]}-OFL.txt").read_text(encoding="utf-8")
        assert "SIL OPEN FONT LICENSE Version 1.1" in licence


def test_default_template_uses_noto():
    assert STANDARD.font_pdf == "NotoSans"


def test_selftest_checks_fonts():
    assert "passed" in selftest.check_pdf_fonts()


def test_selftest_fails_without_a_font(monkeypatch, tmp_path):
    monkeypatch.setitem(pdf_fonts.FONT_FILES, "NotoSansSC", "gone.ttf")
    with pytest.raises(selftest.PdfFontsSelfTestError, match="gone.ttf"):
        selftest.run(tmp_path)


def test_selftest_fails_without_uharfbuzz(monkeypatch, tmp_path):
    monkeypatch.setattr("reportlab.pdfbase.ttfonts.uharfbuzz", None)
    with pytest.raises(selftest.PdfFontsSelfTestError, match="uharfbuzz"):
        selftest.run(tmp_path)


def test_selftest_fails_when_shaping_does_nothing(monkeypatch):
    monkeypatch.setattr(pdf_fonts, "shapeFragWord", lambda word, *a, **k: word)
    with pytest.raises(selftest.PdfFontsSelfTestError, match="shap"):
        selftest.check_pdf_fonts()


# --- long text ------------------------------------------------------------------------
def test_long_nepali_note_wraps_over_pages(tmp_path, sample_steps, settings):
    """A paragraph split over two pages keeps its shaped words."""
    note = " ".join(NEPALI_WORDS * 90)
    steps = [Step(sample_steps[0].image_path, "Long", extra={"actual": note})]
    pdf = _export(tmp_path, steps, settings)
    want = [g for word in NEPALI_WORDS for g in expected_glyphs(word)]
    space = _outline(_font_file(REGULAR), 3)  # an empty outline
    assert space == ()
    got = [g for page in pdf.pages[1:] for name, out in drawn_text(page) if name == REGULAR for g in out if g]
    assert got == want * 90
