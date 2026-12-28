# 127 · Long PDF headers and footers stay on the page

role: backend
depends: —
size: S

**Story:** As a tester with a long project title, I want the PDF header and footer to fit, so that the report looks professional.

**Why:** Bug B7, reproduced: `_decorate` draws them on one line with no width limit.

## Acceptance criteria
- [x] Given a header or title wider than the page, then it is shortened with "…" and stays inside the margins.
- [x] Given a long footer, then it is shortened and the page number is still shown in full.
- [x] Given short text, then the page is the same as today.
- [x] Given a logo and a long header, then they don't overlap.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/pdf_export.py (`_decorate`)
- tests/test_export_pdf.py (header tests)

## Files to change
- src/snapdoc/export/pdf_export.py
- tests/test_export_pdf.py

## Tests to add
- `test_long_header_fits`, `test_long_footer_keeps_page_number`, `test_long_header_clear_of_logo`.

## Ready-to-paste prompt
```
Do card 127 (docs/tasks/127-pdf-long-header-footer.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/127-pdf-long-header-footer.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: long PDF headers and footers fit the page (card 127)".
```
