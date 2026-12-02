# 29 · Word: logo in the header and an optional cover page

**Why:** Reports that carry the company logo look official; a cover page is what leads expect on top.

**Status:** todo  ·  **Role:** backend  ·  **Size:** M  ·  **Depends on:** 28  ·  **Roadmap item:** Report templates

**Story:** As a test lead, I want the Word report to show our logo in the header and, when I ask
for it, a cover page, so that the evidence matches company branding.

## Acceptance criteria
- [ ] Given a readable logo, when I export Word, then every page header shows it at the template's `logo_height_in`, left of the header text
- [ ] Given `cover_page` on, when I export Word, then page 1 holds the logo (at `cover_logo_height_in`), title, summary table and description, has no header or footer, and step 1 starts on page 2
- [ ] Given `cover_page` off and no logo, when I export Word, then the report is the same as before this card (same page count as today)
- [ ] Given a logo path that is missing or not an image, when I export Word, then the export succeeds without a logo (no exception)
- [ ] Given a huge logo (4000×4000 px), when I export Word, then it is scaled to the logo height and the header does not push the screenshots onto extra pages
- [ ] Checked by hand once: `soffice --headless --convert-to pdf` of a 3-step report with cover shows 4 pages and no blank page
- [ ] ruff, ruff format, mypy, pytest pass; `docx_export.py` stays under 300 lines

## Files to read
- CLAUDE.md (Word gotchas), docs/adr/0001-report-layout-and-logo.md
- src/snapdoc/export/docx_export.py (`_build`: header, footer and title block parts)
- src/snapdoc/export/common.py (`logo_file`, `logo_size_in` from card 28)
- tests/test_export_docx.py (fixtures and style)

## Files to change
- src/snapdoc/export/docx_parts.py (new: header-with-logo and cover-page builders, so `docx_export.py` stays small)
- src/snapdoc/export/docx_export.py (call them)
- tests/test_export_docx.py

## Steps
1. Move header building into `docx_parts.py` and add the logo as a picture run in the header paragraph
   (header text right-aligned via a right tab stop, or a 2-cell header table).
2. Cover page: `sec.different_first_page_header_footer = True` with an empty first-page header/footer;
   logo, title, summary table, description; keep `page_break_before` on step headings (CLAUDE.md gotcha).
3. Keep >=1.6 in of room above images; the header logo must not shrink that room.

## Tests to add
- `tests/test_export_docx.py`: `test_logo_in_header`, `test_cover_page_has_no_header`, `test_no_cover_no_logo_unchanged`,
  `test_missing_logo_still_exports`, `test_huge_logo_scaled_to_template_height`.

## Ready-to-paste prompt
```
Do card 29 (docs/tasks/29-word-logo-cover.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
check the layout once with LibreOffice, tick the acceptance criteria, write your notes to changes/29-word-logo-cover.md
(not CHANGELOG.md, not the board), and open a PR titled "feat: Word logo and cover page (card 29)".
```
