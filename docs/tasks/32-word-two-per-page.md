# 32 · Word: two screenshots per page

**Why:** Long runs (40+ steps) make 40+ page reports; two per page halves that.

**Status:** todo  ·  **Role:** backend  ·  **Size:** M  ·  **Depends on:** 28, 29 (same file)  ·  **Roadmap item:** Report templates

**Story:** As a tester with a long run, I want two steps on each page of the Word report, so that
the report is shorter to print, email and read.

## Acceptance criteria
- [x] Given 4 steps and `steps_per_page` 2, when I export Word, then steps 1+2 share a page and 3+4 share the next (only the first heading of each pair has `page_break_before`)
- [x] Given 5 steps (odd), when I export Word, then the last page holds step 5 alone, at the same half-page size (not stretched)
- [x] Given a very tall screenshot (400×4000 px), when it is in a pair, then it shrinks to fit its half of the page and never spills onto a page of its own
- [x] Given a step with status, expected and actual notes, when it is in a pair, then its image box shrinks by `status_lines_height_in` so the pair still fits
- [x] Given `steps_per_page` 1, when I export Word, then the output is unchanged
- [x] Checked by hand once with LibreOffice (`soffice --headless --convert-to pdf`): 5 mixed-size steps give 1 front page + 3 step pages and no blank page
- [x] ruff, ruff format, mypy, pytest pass; `docx_export.py` stays under 300 lines

## Files to read
- CLAUDE.md (Word gotchas: `page_break_before`, >=1.6 in room above images)
- src/snapdoc/export/docx_export.py (the steps loop in `_build`)
- src/snapdoc/export/common.py (`step_pages`, `fit_image`, `status_lines_height_in`)
- src/snapdoc/export/templates.py (`pair_gap_in`)
- tests/test_export_docx.py

## Files to change
- src/snapdoc/export/docx_export.py (loop over `step_pages`)
- src/snapdoc/export/docx_parts.py (a step-block helper, if it keeps `docx_export.py` small)
- tests/test_export_docx.py

## Steps
1. Loop over `step_pages(len(steps), s.steps_per_page)`.
2. Image box per step in a pair: height = `(content_h - 2 * 1.6 - pair_gap_in) / 2`; width unchanged.
3. Only the first heading on each page gets `page_break_before`.
4. Convert one sample with LibreOffice and look at it before opening the PR (CLAUDE.md).

## Tests to add
- `tests/test_export_docx.py`: `test_two_per_page_breaks_every_other_heading`, `test_two_per_page_odd_count`,
  `test_two_per_page_tall_image_fits_half`, `test_two_per_page_with_notes_fits`, `test_one_per_page_unchanged`.

## Ready-to-paste prompt
```
Do card 32 (docs/tasks/32-word-two-per-page.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
check the layout once with LibreOffice, tick the acceptance criteria, write your notes to changes/32-word-two-per-page.md
(not CHANGELOG.md, not the board), and open a PR titled "feat: two screenshots per page in Word (card 32)".
```
