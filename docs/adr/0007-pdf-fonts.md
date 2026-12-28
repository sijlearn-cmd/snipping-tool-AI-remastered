# 0007. Fonts for PDF text in any language

- Status: proposed            (later "accepted" or "superseded by NNNN")
- Date: 2026-12-28
- Decided by: the architect agent (card 131, bug B3); no owner choice needed, since the fix is free and small

## Context
The PDF export uses Helvetica, a font built into every PDF reader. It only has Western European letters, so
Polish, Czech, Vietnamese, Cyrillic, Nepali and Chinese letters print as black boxes. We reproduced this in
a real SnapDoc export (title, step heading and header).

Two things are needed to fix it:
- **Fonts that have the letters.** ReportLab, our PDF library, never switches to another font by itself.
- **Shaping for Nepali.** In Devanagari, the script of Nepali and Hindi, letters join and swap places. A
  helper library (`uharfbuzz`) works out the right shapes before the text is drawn.

## Options
| | 1. Bundle open fonts | 2. Use the PC's own fonts | 3. Mix: bundle small ones, Chinese from the PC |
|---|---|---|---|
| Fonts, installed / compressed | 12.3 / 5.3 MB | 0 MB | 1.7 / 0.65 MB |
| Licence | SIL OFL 1.1: bundling and embedding allowed | may not ship them; embedding depends on each font | both rules apply |
| Windows | same PDF on every PC | Nirmala UI, Microsoft YaHei (not tested) | Chinese depends on the PC |
| Mac and Linux | same PDF | different fonts on each; some refused | Chinese may be missing |
| Testable in CI | yes | no, CI has other fonts | only partly |

"Compressed" is `xz -9`, close to what the installer does. Option 2 still needs `uharfbuzz` for Nepali.

**Sources for option 2:** web search summaries of Microsoft's pages, because `learn.microsoft.com` is blocked
here (403). They say Windows 11 includes Nirmala UI (`Nirmala.ttf`, covers Devanagari) and Microsoft YaHei
(`Msyh.ttc`), that redistribution is generally not allowed, and that embedding follows each font's own flag
(`learn.microsoft.com/typography/fonts/font-faq`). Mac: Apple's Tahoe list has Arial Unicode; Kohinoor
Devanagari and PingFang are not confirmed. Linux fonts vary by distro.

**Licence for option 1:** the `OFL.txt` files in `google/fonts` were read. The OFL FAQ
(`openfontlicense.org/ofl-faq`) allows bundling with software and embedding in documents. We ship each
`OFL.txt` with its font. In the Chinese font's licence the reserved name is "Source", not "Noto".

## Measured
Linux container, Python 3.13, ReportLab 5.1.3, uharfbuzz 0.57.0. Pages were turned into images and looked at;
Chromium's drawing of the same Nepali words was the reference. **Nothing was tested on Windows or Mac.**

| Tried | Result |
|---|---|
| Noto Sans: Polish, Czech, Vietnamese, Greek, Cyrillic | correct |
| Devanagari without shaping | wrong: unjoined letters, visible halant marks, short-i sign on the wrong side |
| Devanagari in a `Paragraph` with `shaping=1` and `uharfbuzz` | **correct**: 9 test words match Chromium; bold, wrapping and a line mixed with Latin and Chinese also work |
| `canvas.drawString(..., shaping=True)` | **not shaped, and no error**: it also needs `rlbidi`, and pip found no Windows Python 3.12 wheel for that |
| Header, footer, watermark as a one-line shaped `Paragraph` | correct: right-aligned, centred, and rotated 30° |
| Splitting text by font in a real SnapDoc export (about 10 lines) | works |
| OpenType/CFF fonts (`NotoSansSC-Regular.otf`) | refused by ReportLab |
| Registering 6 fonts | 0.10 s |
| One-step export with three scripts | 0.05 s (was 0.03 s); 52 kB (was 3.6 kB), as only used letters are embedded |

Test words: नेपाली क्षेत्र श्रेष्ठ राष्ट्रिय कृष्ण विद्यार्थी हिन्दी कार्यक्रम त्रुटि

| Font file | Raw bytes | Compressed bytes |
|---|---|---|
| Noto Sans Regular / Bold | 621,572 / 631,484 | 239,056 / 245,708 |
| Noto Sans Devanagari Regular / Bold | 243,520 / 250,176 | 80,820 / 84,232 |
| Noto Sans SC Regular (Chinese) | 10,595,892 | 4,636,724 |
| Not chosen: Noto Sans SC Bold | 10,585,448 | 4,738,384 |
| Not chosen: Droid Sans Fallback Full (Apache-2.0) | 4,033,576 | 1,639,232 |

## Decision
1. **Option 1: bundle** Noto Sans (Regular, Bold), Noto Sans Devanagari (Regular, Bold) and Noto Sans SC
   (Regular), and add `uharfbuzz` as a normal dependency (Windows wheel 1.6 MB, 3.5 MB unpacked).
   Total: about **+16 MB installed and +7 MB in the installer**, on an app of about 220 MB.
2. **One new file, `export/pdf_fonts.py`,** registers the fonts and splits text into runs, each in a
   `<font name=...>` tag. In bold text it must name the bold font: a plain name came out regular in our test.
3. **All text goes through shaped `Paragraph`s,** including header, footer and watermark, which use
   `drawString`-style calls today. The header's `stringWidth` (room for the logo) must measure the runs too.
4. **Default font:** `font_pdf` becomes Noto Sans. A user template naming Helvetica or Times-Roman still works;
   the bundled fonts fill in only the letters it lacks.
5. **Letters no bundled font has** still print as a box. The log gets one warning naming the scripts (such as
   "HANGUL"), never the text itself. This is our own choice: the export never fails, and a "?" could be
   mistaken for something the tester typed. A message in the app can be a later card.
6. **The Chinese font** must be a static Regular TTF. Google's variable font defaults to weight 100 (Thin), so
   make the static one once with `fontTools` instancer, and record its source and SHA-256.

Why not the others: with the PC's fonts, reports differ per PC and CI can't check them. The mix needs two code
paths to save about 10.6 MB; a new ADR could add it later for Korean or Thai.

## Consequences
- **Still not covered:** Korean, Thai, Arabic, Hebrew, Bengali and Tamil. Arabic and Hebrew also need
  right-to-left support (`rlbidi`).
- **Searching or copying Nepali from the PDF is unreliable.** It looks right on the page, but extracted text
  loses letters ("परीक्षण" came out as "परीण"). Chinese and Latin extract fine. The user guide should say so.
- Chinese headings are not bold; adding SC Bold would cost 10.6 MB (4.7 MB compressed).
- Japanese and Traditional Chinese letters appear in their mainland-Chinese shapes. SC covers 100% of the
  GB2312, Big5 and Japanese (JIS) letters we tested.
- **To shrink it:** Droid Sans Fallback instead of SC saves 6.6 MB (3.0 MB compressed), but covers 99.4% of
  Big5 and 97.8% of the Japanese letters.
- Without `uharfbuzz`, shaping turns off silently, so tests and `--self-test` must check for it.
- All PDFs change look slightly (Noto Sans instead of Helvetica), so line breaks may move.
- The Git repo grows by about 12 MB of font files.
- Changing `font_pdf` alone is not enough: the `small` style and the contents entries name no font of their own.
  The app also turns the watermark 45°, while the test here used 30°, so check that page again.

## Follow-up card
**PDF text in any language** · role: backend · size: M · depends: this ADR

**Story:** As a tester who types names in Nepali, Chinese, Polish or Czech, I want them readable in the PDF.

**Files to change:** `src/snapdoc/export/pdf_fonts.py` (new: registration, splitter), `pdf_export.py`,
`pdf_parts.py` and `templates.py` (`font_pdf`) in the same folder; `src/snapdoc/fonts/` (new: 5 TTFs, `OFL.txt`
files, a short source note); `pyproject.toml` (`uharfbuzz`, package data, a ReportLab minimum that has shaping;
5.1.3 is the tested one); `packaging/snapdoc.spec`; `src/snapdoc/selftest.py`; `tests/test_pdf_fonts.py` (new);
`tests/test_export_pdf.py`; `CLAUDE.md`.

**Acceptance criteria**
- [ ] Given Polish, Czech, Nepali and Chinese text in the title, captions, notes, info table, contents page,
      header, footer and watermark, when I export a PDF, then every letter is readable in each place. The
      rendered pages were looked at, not only checked by tests.
- [ ] Given the 9 test words above, when they are drawn, then a test finds the shaped glyphs in the PDF. It
      compares glyphs, not extracted text, and fails if shaping is off.
- [ ] Given bold text in Nepali, when I export, then it uses the bold Devanagari font.
- [ ] Given a long header and a logo, when I export, then they don't overlap; a long watermark stays on one line.
- [ ] Given a user template with `font_pdf` set to Helvetica or Times-Roman, when I export, then it still works
      and letters missing from that font come from the bundled ones.
- [ ] Given Korean text, when I export, then the export succeeds and the log names the script, not the text.
- [ ] Given the packaged Windows app, when `--self-test` runs, then it fails if a font or `uharfbuzz` is missing.
- [ ] Given `src/snapdoc/fonts/`, then each font has its licence, and the static SC font's source, the way it
      was made and its SHA-256 are recorded; a test checks the hash.
