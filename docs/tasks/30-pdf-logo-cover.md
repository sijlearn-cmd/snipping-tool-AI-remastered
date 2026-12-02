# 30 · PDF: logo in the header and an optional cover page

**Why:** Same branding in the PDF as in Word (card 29), so both formats look alike.

**Status:** todo  ·  **Role:** backend  ·  **Size:** M  ·  **Depends on:** 28  ·  **Roadmap item:** Report templates

**Story:** As a test lead, I want the PDF report to show our logo in the header and, when I ask
for it, a cover page, so that the evidence matches company branding.

## Acceptance criteria
- [ ] Given a readable logo, when I export PDF, then every page shows it in the header at the template's `logo_height_in`, left of the header text
- [ ] Given `cover_page` on, when I export PDF, then page 1 holds the logo (at `cover_logo_height_in`), title, summary table and description, without header, footer or page number, and step 1 starts on page 2
- [ ] Given `cover_page` off and no logo, when I export PDF, then the page count is the same as today (1 + steps)
- [ ] Given a logo path that is missing or not an image, when I export PDF, then the export succeeds without a logo
- [ ] Given a very wide logo (3000×100 px), when I export PDF, then its width is capped (via `logo_size_in`) and it does not overlap the header text
- [ ] ruff, ruff format, mypy, pytest pass; `pdf_export.py` stays under 300 lines

## Files to read
- CLAUDE.md, docs/adr/0001-report-layout-and-logo.md
- src/snapdoc/export/pdf_export.py (`_build`, `NumberedCanvas._decorate`)
- src/snapdoc/export/common.py (`logo_file`, `logo_size_in` from card 28)
- tests/test_export_pdf.py (fixtures and pypdf style)

## Files to change
- src/snapdoc/export/pdf_export.py
- tests/test_export_pdf.py

## Steps
1. In `_decorate`, draw the logo with `self.drawImage(..., preserveAspectRatio=True, mask="auto")`; skip
   decoration on page 1 when `cover_page` is on (page numbers still count it, or start at the cover: say which in the notes).
2. Cover page: title block + logo before the first `PageBreak`; reuse the summary table code.
3. If the file grows near 300 lines, move cover-building into `export/pdf_parts.py` (allowed new file).

## Tests to add
- `tests/test_export_pdf.py`: `test_logo_drawn_on_each_page` (pypdf: page has an image XObject beyond the screenshot),
  `test_cover_page_has_no_footer_text`, `test_no_cover_no_logo_page_count_unchanged`,
  `test_missing_logo_still_exports`, `test_wide_logo_capped`.

## Ready-to-paste prompt
```
Do card 30 (docs/tasks/30-pdf-logo-cover.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/30-pdf-logo-cover.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: PDF logo and cover page (card 30)".
```
