# 133 · PDF text in any language

role: backend
depends: 127, 131
size: M

**Story:** As a tester who types names in Nepali, Chinese, Polish or Czech, I want them readable in the PDF.

**Why:** Bug B3. The design is decided in [ADR 0007](../adr/0007-pdf-fonts.md): bundle Noto Sans fonts and add `uharfbuzz`.
It touches more files than the usual four, because the fonts, the package and the installer must change together.

## Acceptance criteria
- [ ] Given Polish, Czech, Nepali and Chinese text in the title, captions, notes, info table, contents page, header, footer and watermark, when I export a PDF, then every letter is readable in each place. The rendered pages were looked at, not only checked by tests.
- [ ] Given the 9 test words in ADR 0007, when they are drawn, then a test finds the shaped glyphs in the PDF (not extracted text), and it fails if shaping is off.
- [ ] Given bold text in Nepali, then it uses the bold Devanagari font.
- [ ] Given a long header and a logo, then they don't overlap; a long watermark stays on one line.
- [ ] Given a watermark wider than the page, then it stays inside the page (reported during card 127, not reproduced).
- [ ] Given a user template with `font_pdf` set to Helvetica or Times-Roman, then it still works and missing letters come from the bundled fonts.
- [ ] Given Korean text, then the export succeeds and the log names the script, never the text.
- [ ] Given the packaged Windows app, when `--self-test` runs, then it fails if a font or `uharfbuzz` is missing.
- [ ] Given `src/snapdoc/fonts/`, then each font has its licence, and the static SC font's source, how it was made and its SHA-256 are recorded; a test checks the hash.
- [ ] Each new test was seen to fail before the change (say so in the PR).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/adr/0007-pdf-fonts.md
- src/snapdoc/export/pdf_export.py, pdf_parts.py, templates.py (`font_pdf`)
- packaging/snapdoc.spec
- src/snapdoc/selftest.py
- pyproject.toml
- tests/test_export_pdf.py

## Files to change
- src/snapdoc/export/pdf_fonts.py (new), pdf_export.py, pdf_parts.py, templates.py
- src/snapdoc/fonts/ (new: 5 TTFs, `OFL.txt` files, a short source note)
- pyproject.toml, packaging/snapdoc.spec, src/snapdoc/selftest.py
- tests/test_pdf_fonts.py (new), tests/test_export_pdf.py
- CLAUDE.md

## Tests to add
- `tests/test_pdf_fonts.py`: run splitting, shaped glyphs, bold font, unsupported script warning, font hash.

## Ready-to-paste prompt
```
Do card 133 (docs/tasks/133-pdf-any-language.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/133-pdf-any-language.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: PDF text in any language (card 133)".
```
