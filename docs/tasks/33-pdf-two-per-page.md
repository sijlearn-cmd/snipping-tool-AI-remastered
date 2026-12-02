# 33 · PDF: two screenshots per page

**Why:** Same shorter reports as card 32, in the PDF.

**Status:** todo  ·  **Role:** backend  ·  **Size:** M  ·  **Depends on:** 28, 30 (same file)  ·  **Roadmap item:** Report templates

**Story:** As a tester with a long run, I want two steps on each page of the PDF report, so that
the report is shorter to print, email and read.

## Acceptance criteria
- [ ] Given 4 steps and `steps_per_page` 2, when I export PDF, then the PDF has 1 front page + 2 step pages (pypdf page count)
- [ ] Given 5 steps (odd), when I export PDF, then it has 1 + 3 pages and the last page shows only step 5
- [ ] Given a very tall screenshot (400×4000 px) in a pair, when I export PDF, then it fits its half page (no extra page; reportlab raises no "too large" error)
- [ ] Given a step with status and notes in a pair, when I export PDF, then the pair still fits on one page
- [ ] Given `steps_per_page` 1, when I export PDF, then the page count is unchanged (1 + steps)
- [ ] ruff, ruff format, mypy, pytest pass; `pdf_export.py` stays under 300 lines

## Files to read
- CLAUDE.md
- src/snapdoc/export/pdf_export.py (the steps loop in `_build`)
- src/snapdoc/export/common.py (`step_pages`, `fit_image`, `status_lines_height_in`)
- src/snapdoc/export/templates.py (`pair_gap_in`)
- tests/test_export_pdf.py

## Files to change
- src/snapdoc/export/pdf_export.py
- src/snapdoc/export/pdf_parts.py (only if card 30 created it, or to keep `pdf_export.py` under 300 lines)
- tests/test_export_pdf.py

## Steps
1. Loop over `step_pages(...)`; one `PageBreak` per group, `Spacer(pair_gap_in)` between the two steps.
2. Half-height image box: `(content_h - 2 * 1.1 - pair_gap_in) / 2`, minus `status_lines_height_in`.
3. Wrap each step in `KeepTogether` so a heading is never split from its image.

## Tests to add
- `tests/test_export_pdf.py`: `test_two_per_page_page_count`, `test_two_per_page_odd_count`,
  `test_two_per_page_tall_image_fits`, `test_two_per_page_with_notes_fits`, `test_one_per_page_unchanged`.

## Ready-to-paste prompt
```
Do card 33 (docs/tasks/33-pdf-two-per-page.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/33-pdf-two-per-page.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: two screenshots per page in PDF (card 33)".
```
