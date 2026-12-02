# 35 · PDF: table of contents and bookmarks

**Why:** Same quick navigation as card 34, in the PDF; PDF readers also show a bookmark sidebar.

**Status:** todo  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** 28, 33 (same file)  ·  **Roadmap item:** Report templates

**Story:** As a test lead, I want a contents page and PDF bookmarks for every step, so that I can
jump to any step in a long PDF report.

## Acceptance criteria
- [x] Given `table_of_contents` on and 3 steps, when I export PDF, then a "Contents" page lists the 3 step headings with their real page numbers
- [x] Given the PDF is opened, when I look at the bookmarks (outline), then there is one per step pointing at its page
- [x] Given 60 steps, when I export PDF, then the contents may run over 2 pages and the page numbers are still correct (reportlab `multiBuild`)
- [x] Given a caption with `<` or `&`, when I export PDF, then the contents entry shows it correctly (escaped)
- [x] Given `table_of_contents` on and 0 steps, when I export PDF, then no contents page is written
- [x] Given `table_of_contents` off, when I export PDF, then the page count is unchanged and "Page X of Y" is still right
- [x] ruff, ruff format, mypy, pytest pass; `pdf_export.py` stays under 300 lines

## Files to read
- CLAUDE.md
- src/snapdoc/export/pdf_export.py (`_build`, `NumberedCanvas`)
- src/snapdoc/export/pdf_parts.py (if cards 30/33 created it)
- src/snapdoc/export/common.py (`step_heading`)
- tests/test_export_pdf.py

## Files to change
- src/snapdoc/export/pdf_export.py
- src/snapdoc/export/pdf_parts.py (contents builder, if it keeps `pdf_export.py` small)
- tests/test_export_pdf.py

## Steps
1. Use reportlab's `TableOfContents` with an `afterFlowable` hook on a `SimpleDocTemplate` subclass that
   calls `notify("TOCEntry", ...)` and `canv.bookmarkPage` / `addOutlineEntry` for step headings.
2. Switch to `doc.multiBuild(story, canvasmaker=NumberedCanvas)`; check "Page X of Y" still works
   (the two-pass canvas is rebuilt on each pass). This is the risky part: test it first.

## Tests to add
- `tests/test_export_pdf.py`: `test_contents_page_lists_steps_with_pages`, `test_outline_has_one_bookmark_per_step`,
  `test_long_contents_page_numbers_correct`, `test_contents_escapes_caption`, `test_no_contents_without_steps`,
  `test_contents_off_unchanged`.

## Ready-to-paste prompt
```
Do card 35 (docs/tasks/35-pdf-contents.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/35-pdf-contents.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: table of contents in PDF (card 35)".
```
