"""PDF text in any language: picks a font that has each letter and joins Nepali letters (ADR 0007).

ReportLab draws text in one font and never looks for another one when a letter is missing. So `ReportFonts`
cuts text into *runs*, each with a font that has its letters, and `TextParagraph` draws them.

*Shaping* means choosing the right letter forms: in Devanagari (the script of Nepali and Hindi) letters join
and swap places. HarfBuzz (`uharfbuzz`) does that. Only runs that need it are shaped, because a shaped word
can't be searched reliably in the PDF.

Import this module inside functions: it loads ReportLab, which would slow down the app's start.
"""

from __future__ import annotations

import logging
import unicodedata
from functools import cache
from itertools import groupby
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib.fonts import addMapping
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics, ttfonts
from reportlab.pdfbase.ttfonts import TTFont, shapeFragWord
from reportlab.platypus import Paragraph, Table
from reportlab.platypus.paragraph import _getFragWords, _processed_frags  # type: ignore[attr-defined]
from reportlab.platypus.tableofcontents import TableOfContents

log = logging.getLogger(__name__)

FONT_DIR = Path(__file__).resolve().parents[1] / "fonts"
FONT_FILES = {
    "NotoSans": "NotoSans-Regular.ttf",
    "NotoSans-Bold": "NotoSans-Bold.ttf",
    "NotoSansDevanagari": "NotoSansDevanagari-Regular.ttf",
    "NotoSansDevanagari-Bold": "NotoSansDevanagari-Bold.ttf",
    "NotoSansSC": "NotoSansSC-Regular.ttf",  # no bold: it would add 10.6 MB
}
DEFAULT = "NotoSans"
# Fonts a template may name -> the bold one. The first three are built into every PDF reader.
BOLD = {
    "Helvetica": "Helvetica-Bold",
    "Times-Roman": "Times-Bold",
    "Courier": "Courier-Bold",
    "NotoSans": "NotoSans-Bold",
}
_DEVANAGARI = (range(0x0900, 0x0980), range(0xA8E0, 0xA900))
_JOINERS = "\u200c\u200d"  # invisible: they tell the shaper how to join letters
_VIRAMA = "\u094d"  # joins the letter before it to the next one
_BOX = "\u25a1"  # a white square, drawn for letters no font has (some PDF readers show nothing otherwise)
_ASCENT = 0.9  # first baseline below the top of a paragraph, as a part of the font size


# --- the font files ---------------------------------------------------------------------
@cache
def _letters(name: str) -> frozenset[int]:
    """Register a bundled font with ReportLab (once); returns the characters it has."""
    font = TTFont(name, str(FONT_DIR / FONT_FILES[name]))
    pdfmetrics.registerFont(font)
    for bold in (0, 1):
        for italic in (0, 1):
            addMapping(name, bold, italic, name)  # we always name the exact font, so <b> must not change it
    return frozenset(font.face.charToGlyph)  # a copy: shaping adds private entries to the original


def _has(font: str, ch: str) -> bool:
    if font in FONT_FILES:
        return ord(ch) in _letters(font)
    try:
        ch.encode("cp1252")  # what the fonts built into PDF readers can show
        return True
    except UnicodeEncodeError:
        return False


def problems() -> list[str]:
    """What is broken in this installation, in words ([] = nothing). Used by `--self-test`."""
    found = [f"font file missing: {f}" for f in FONT_FILES.values() if not (FONT_DIR / f).is_file()]
    if not getattr(ttfonts, "uharfbuzz", None):
        found.append("uharfbuzz is missing, so Nepali letters would not join")
    if not found:
        fonts = ReportFonts(DEFAULT)
        joined: Any = fonts.paragraph("क्षेत्र", ParagraphStyle("check", fontName=DEFAULT))
        joined.wrap(500, 500)
        if not any(isinstance(t, ttfonts.ShapedStr) for w in joined.frags for _, t in w[1:]):
            found.append("text is not shaped, so Nepali letters would not join")
    return found


# --- drawing ----------------------------------------------------------------------------
def _shape(word: list) -> list:
    """One of ReportLab's words, `[width, (style, text), ...]`, with its Nepali parts shaped.

    ReportLab can shape a word itself, but it uses the first font for the whole word. That draws wrong letters
    when two fonts touch, as in "(नेपाली)". So each font's part is shaped on its own here.
    """
    parts: list = []
    width = 0.0
    for font, group in groupby(
        word[1:], key=lambda part: None if hasattr(part[0], "cbDefn") else part[0].fontName
    ):
        same = list(group)
        text = "".join(t for _, t in same)
        size = sum(pdfmetrics.stringWidth(t, f.fontName, f.fontSize) for f, t in same) if font else 0.0
        if font in FONT_FILES and _needs_shaping(text):
            size, *same = shapeFragWord([size, *same])
        parts += same
        width += size
    return type(word)([width, *parts]) if parts else word


def _needs_shaping(text: str) -> bool:
    return any(ch in block for ch in map(ord, text) for block in _DEVANAGARI) or any(
        unicodedata.combining(ch) for ch in text
    )


class TextParagraph(Paragraph):
    """A Paragraph that shapes words in more than one font. `plain` is the text as typed."""

    plain = ""
    frags: Any  # styled texts at first, words once the text is cut into lines

    def breakLines(self, width: Any) -> Any:
        if self.frags and not _processed_frags(self.frags):  # not yet cut into words
            first = width[0] if isinstance(width, (list, tuple)) else width
            self.frags = [_shape(word) for word in _getFragWords(self.frags, first)]
        para = super().breakLines(width)
        if getattr(para, "kind", 0) == 1 and para.lines:
            # Same distance to the first line whatever fonts are in it, so text doesn't jump up or down.
            para.lines[0].ascent = _ASCENT * para.lines[0].fontSize
        return para

    def split(self, availWidth: float, availHeight: float) -> list:
        parts: list[Any] = super().split(availWidth, availHeight)
        if parts and parts[0] is not self:
            parts[0].plain = self.plain  # a heading over two pages is still one heading
        return parts


class Contents(TableOfContents):
    """ReportLab's contents table, with entries drawn as `TextParagraph`s."""

    _lastEntries: list[tuple[int, str, int, str]]  # (level, markup, page, bookmark key)

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        size = super().wrap(availWidth, availHeight)  # also sets up the dots and page numbers
        if not self._lastEntries:  # first pass: nothing known yet
            return size
        rows = []
        for level, text, page, key in self._lastEntries:
            end = f'<onDraw name="drawTOCEntryEnd" label="{page},{level},{key!r}"/>'
            rows.append([TextParagraph(f'<a href="#{key}">{text}</a>{end}', self.getLevelStyle(level))])
        self._table = Table(rows, colWidths=(availWidth,), style=self.tableStyle)
        self.width, self.height = self._table.wrapOn(self.canv, availWidth, availHeight)
        return self.width, self.height


class ReportFonts:
    """The fonts of one report: the template's font, plus the bundled ones for letters it lacks."""

    def __init__(self, font_pdf: str) -> None:
        name = font_pdf.replace(" ", "") if font_pdf.replace(" ", "") in BOLD else font_pdf
        if name not in BOLD:
            log.warning("PDF: unknown template font %r, using %s", font_pdf, DEFAULT)
            name = DEFAULT
        self.regular, self.bold = name, BOLD[name]
        self._missing: set[str] = set()
        self._fitted: dict[tuple[str, float, float], str] = {}  # the header is the same on every page
        for font in FONT_FILES:
            _letters(font)

    # --- choosing fonts ---
    def _pick(self, ch: str, bold: bool, current: str) -> str:
        """The font for one character ("" = no font has it); `current` is the font of the character before it ("" = none)."""
        follows = ch.isspace() or ch in _JOINERS or unicodedata.combining(ch)
        if follows and current and _has(current, ch):
            return current  # keeps words whole, and accents with their letter
        weight = "-Bold" if bold else ""
        if any(ord(ch) in block for block in _DEVANAGARI) and _has(f"NotoSansDevanagari{weight}", ch):
            return (
                f"NotoSansDevanagari{weight}"  # Noto Sans has these letters too, but not their joined forms
            )
        for font in (self.bold if bold else self.regular, f"NotoSans{weight}", "NotoSansSC"):
            if ch.isspace() or _has(font, ch):
                return font
        return ""

    def runs(self, text: str, bold: bool = False) -> list[tuple[str, str]]:
        """[(font name, text)]: `text` cut where the font has to change."""
        found: list[tuple[str, str]] = []
        for ch in unicodedata.normalize("NFC", text):
            invisible = unicodedata.category(ch) in ("Cc", "Cf") and not ch.isspace()
            font = self._pick(ch, bold, found[-1][0] if found else "")
            if invisible and not (ch in _JOINERS and "Devanagari" in font):
                continue
            if not font:
                self._missing.add(_script(ch))
                font, ch = "NotoSansSC", _BOX
            if found and found[-1][0] == font:
                found[-1] = (font, found[-1][1] + ch)
            else:
                found.append((font, ch))
        return found

    def log_missing(self) -> None:
        """One warning that names the scripts no font has. Never the text: it may be private."""
        if self._missing:
            log.warning(
                "PDF: no bundled font for some letters, scripts: %s", ", ".join(sorted(self._missing))
            )

    # --- paragraphs ---
    def markup(self, text: str, bold: bool = False, breaks: bool = False) -> str:
        """`text` as ReportLab paragraph markup. `breaks` keeps the typed line breaks."""
        if breaks:
            lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
            return "<br/>".join(self.markup(line, bold) for line in lines)
        return "".join(f'<font name="{font}">{escape(run)}</font>' for font, run in self.runs(text, bold))

    def paragraph(self, text: str, style: ParagraphStyle, bold: bool = False) -> TextParagraph:
        """A paragraph of typed text (no markup)."""
        para = TextParagraph(self.markup(text, bold), style)
        para.plain = text
        return para

    # --- single lines (header, footer, watermark) ---
    def _line(
        self, text: str, size: float, bold: bool = False, color: Any = None
    ) -> tuple[TextParagraph, float]:
        """A one-line paragraph and its width in points."""
        style = ParagraphStyle("Line", fontName=self.regular, fontSize=size, leading=size * 1.2)
        if color is not None:
            style.textColor = color
        # Hard spaces: a paragraph would join several normal spaces into one, or break the line there.
        para = self.paragraph("".join("\xa0" if ch.isspace() else ch for ch in text), style, bold)
        para.wrap(1e6, 1e6)
        return para, sum(para.getActualLineWidths0()) if text else 0.0

    def width(self, text: str, size: float, bold: bool = False) -> float:
        """Width in points of `text` on one line."""
        return self._line(text, size, bold)[1]

    def draw_line(
        self,
        canvas: Any,
        x: float,
        y: float,
        text: str,
        size: float,
        color: Any,
        align: float = 0,
        bold: bool = False,
    ) -> None:
        """Draw one line with its baseline at `y`. `align`: how much of the text is left of `x` (0, 0.5 or 1)."""
        if not text:
            return
        para, width = self._line(text, size, bold, color)
        para.drawOn(canvas, x - width * align, y - para.height + _ASCENT * size)

    def fit(self, text: str, size: float, width: float) -> str:
        """`text`, or as much of its start as fits in `width` points with "…" after it."""
        key = (text, size, width)
        if key not in self._fitted:
            self._fitted[key] = self._cut(*key)
        return self._fitted[key]

    def _cut(self, text: str, size: float, width: float) -> str:
        if self.width(text, size) <= width:
            return text
        keep, too_long = 0, len(text)
        while too_long - keep > 1:  # binary search for the longest start that fits
            mid = (keep + too_long) // 2
            if self.width(text[:mid].rstrip() + "…", size) <= width:
                keep = mid
            else:
                too_long = mid
        while keep and _joined(text[keep - 1], text[keep]):
            keep -= 1  # never cut inside a group of joined letters
        return text[:keep].rstrip() + "…"


def _joined(before: str, after: str) -> bool:
    return (
        unicodedata.category(after).startswith("M")
        or after in _JOINERS
        or before in _JOINERS
        or before == _VIRAMA
    )


def _script(ch: str) -> str:
    """The writing system of a letter, such as "HANGUL"; "SYMBOLS" for anything that isn't a letter."""
    if not unicodedata.category(ch).startswith(("L", "M", "N")):
        return "SYMBOLS"
    return unicodedata.name(ch, "UNKNOWN").split()[0]
