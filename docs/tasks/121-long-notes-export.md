# 121 · Long Expected / Actual notes never break a Word or PDF report

role: backend
depends: —
size: M

**Story:** As a tester who pastes an error log into Actual, I want the report to export with the full note and a readable screenshot, so that I don't lose the report or the evidence.
**Role:** backend · **Size:** M · **Depends on:** — · **Roadmap item:** — (bug: found in the live app check, 2026-12-28)

**Why (reproduced on 0.3.0):** `status_lines_height_in` takes height from the picture's box for each line of notes, with no lower limit, so the picture's height goes below zero. Word export then fails ("value must be in range 0 to..."); PDF export succeeds but prints the screenshot upside down over the text. Measured with status Fail, one Actual note and the Standard template:

| Format | One per page | Two per page |
|---|---|---|
| Word | about 1,920 characters | about 640 characters |
| PDF | about 2,000 characters | about 800 characters |

Just below these limits the picture is only a tiny strip.

**How (our own choice; the developer may change details, not the criteria):**
- Set a smallest readable picture height in one place in `export/common.py` (suggestion: 2.5 in, our own choice), used by both exporters. If the notes leave less room, the notes print in full and the picture moves to the next page.
- `status_lines_height_in` counts characters only; count line breaks too, because a pasted log has many short lines.
- `fit_image` should never return a size of zero or less.
- PDF: `KeepTogether` must still work when a step is taller than a page. Two per page: a step that needs more room may use its own page. Word: keep `page_break_before` and no blank pages (see CLAUDE.md gotchas).

## Acceptance criteria
- [x] Given a 5,000-character Actual note, when exported to Word and to PDF, with one and with two per page, then the export succeeds and the whole note is in the report.
- [x] Given that report, then every screenshot has a positive size, is the right way up, is at least the smallest readable height (or its natural height if smaller) and covers no text.
- [x] Given a note of 60 short lines, then the same holds.
- [x] Given short or no notes, then page count and picture size are the same as today.
- [x] Given a long note, then the report has no blank pages (check Word with `soffice --convert-to pdf`, and look at the pages).
- [x] Each new test was seen to fail before the fix (say so in the PR; the layout guards and the PDF `exports_in_full` pass before the fix by nature).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/common.py (`status_lines_height_in`, `fit_image`)
- src/snapdoc/export/pdf_export.py (`_build`, `step_block`)
- src/snapdoc/export/docx_export.py (`_add_step`, `_build`)
- tests/test_export_pdf.py and tests/test_export_docx.py (the `two_per_page` tests)

## Files to change
- src/snapdoc/export/common.py
- src/snapdoc/export/pdf_export.py
- src/snapdoc/export/docx_export.py
- tests/test_export_pdf.py, tests/test_export_docx.py

## Tests to add
- In both test files: `test_long_note_exports_in_full` (one and two per page), `test_long_note_image_is_readable`, `test_many_short_lines_note`, `test_short_notes_layout_unchanged`.
- `tests/test_export_pdf.py`: `test_long_note_image_not_flipped` (the picture's drawing matrix has positive width and height).

## Ready-to-paste prompt
```
Do card 121 (docs/tasks/121-long-notes-export.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/121-long-notes-export.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: long notes never break a Word or PDF report (card 121)".
```
