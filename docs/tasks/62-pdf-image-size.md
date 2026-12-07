# 62 · PDF: stop images growing

role: backend
depends: 59
size: S

**Story:** As a tester, I want a PDF report to be about as small as the Word report with the same screenshots,
so that choosing PDF doesn't cost me 50-70 % more file size.
**Role:** backend · **Size:** S · **Depends on:** 59 (same file, `pdf_export.py`) · **Roadmap item:** — (bug: report file size)

**Why:** measured: 13.5 MB of PNGs became a 20.3 MB PDF (Word: 13.2 MB). At Standard, Word is 2.5 MB but PDF 4.3 MB.
ReportLab decodes each PNG and stores the raw pixels with plain Flate, losing PNG's row filters and the 256-colour
palette. See [REPORT_SIZE_REQUIREMENTS.md](../REPORT_SIZE_REQUIREMENTS.md) R6.

## Acceptance criteria
- [x] Given the size test set from card 59 at `standard`, then PDF size ≤ 1.3 × Word size (today ~1.7×)
- [x] Given the same set at `original`, then PDF size ≤ 1.3 × Word size (today ~1.5×)
- [x] Given any choice, then the images in the PDF have the same pixel size as in the Word file (check by extracting one image with `pypdf`, already a dev dependency; don't add a new runtime dependency)
- [x] Given the PDF opens in LibreOffice (`soffice --convert-to png`) or `pdftoppm` where available, then pages render (skip the test if neither tool is installed)
- [x] Given the cover page, logo, two-per-page and contents features, then their existing tests still pass
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- docs/REPORT_SIZE_REQUIREMENTS.md (§0 row 3, §3 R6)
- src/snapdoc/export/pdf_export.py (`_build`: the image part only)
- ReportLab docs on how it embeds images (indexed / palette images, `drawImage` vs `Image` flowable): research first, write what you found in the PR

## Files to change
- src/snapdoc/export/pdf_export.py
- tests/test_export_size.py (add the PDF-vs-Word ratio tests)

## Steps
1. Find out first, then change: try (a) handing ReportLab palette ("P" mode) images so it stores an indexed image,
   (b) ReportLab's own image compression options. Measure each on the test set and record the numbers in the PR.
2. If no option reaches 1.3× without a new dependency, stop and report the numbers (CLAUDE.md: stop when blocked)
   with a proposal; don't add a library without the owner's yes.

## Tests to add
- `tests/test_export_size.py`: `test_pdf_close_to_word[standard|original]`, `test_pdf_image_pixel_size_matches`

## Ready-to-paste prompt
```
Do card 62 (docs/tasks/62-pdf-image-size.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/62-pdf-image-size.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: PDF reports no longer grow bigger than their screenshots (card 62)".
```
