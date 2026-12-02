# 34 · Word: table of contents

**Why:** A lead signing off a 60-step report needs to jump straight to the failed steps.

**Status:** todo  ·  **Role:** backend  ·  **Size:** M  ·  **Depends on:** 28, 32 (same file)  ·  **Roadmap item:** Report templates

**Story:** As a test lead, I want a contents list of all steps at the front of the Word report, so
that I can find and open any step quickly.

## Acceptance criteria
- [ ] Given `table_of_contents` on and 3 steps, when I export Word, then after the summary (or cover) there is a "Contents" list with the 3 step headings, each linking to its step
- [ ] Given the report is opened in an app that does not update fields (the owner has no Word), when I view it, then the contents list still shows every step heading (entries are pre-filled, not "Right-click to update")
- [ ] Given Word is used, when the file opens, then page numbers in the list are updated (`w:updateFields` in settings.xml)
- [ ] Given a caption with `&`, `<` or quotes, when I export Word, then the contents entry shows it correctly (XML-escaped)
- [ ] Given `table_of_contents` on and 0 steps, when I export Word, then no contents list is written
- [ ] Given `table_of_contents` off, when I export Word, then the output is unchanged
- [ ] Checked by hand once with LibreOffice (`soffice --headless --convert-to pdf`): the contents page lists every step and no blank page appears
- [ ] ruff, ruff format, mypy, pytest pass; `docx_export.py` stays under 300 lines

## Files to read
- CLAUDE.md (Word gotchas)
- src/snapdoc/export/docx_export.py (`_build`, `_add_page_number_field` for how fields are written)
- src/snapdoc/export/docx_parts.py (from cards 29/32)
- src/snapdoc/export/common.py (`step_heading`, `step_pages`)
- tests/test_export_docx.py

## Files to change
- src/snapdoc/export/docx_parts.py (TOC builder: a `TOC \o "1-1" \h \z` field whose cached result holds one hyperlinked line per step)
- src/snapdoc/export/docx_export.py (call it; add a bookmark on each step heading)
- tests/test_export_docx.py

## Steps
1. Bookmark each step heading (`_Toc_step_N`); write the TOC field with pre-filled entries that link
   to those bookmarks. Pre-filled page numbers may be estimates (front pages + `step_pages` group index);
   Word corrects them when fields update.
2. Set `w:updateFields` in the document settings so Word refreshes the list on open.
3. The contents list goes on its own page (heading "Contents") before step 1.

## Tests to add
- `tests/test_export_docx.py`: `test_contents_lists_every_step`, `test_contents_entries_link_to_bookmarks`,
  `test_update_fields_set`, `test_contents_escapes_caption`, `test_no_contents_without_steps`, `test_contents_off_unchanged`.

## Ready-to-paste prompt
```
Do card 34 (docs/tasks/34-word-contents.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
check the layout once with LibreOffice, tick the acceptance criteria, write your notes to changes/34-word-contents.md
(not CHANGELOG.md, not the board), and open a PR titled "feat: table of contents in Word (card 34)".
```
