# 31 · HTML: logo and a linked table of contents

**Why:** The HTML report is shared in wikis and Jira; it should carry the logo and let readers jump to a step.

**Status:** todo  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** 28  ·  **Roadmap item:** Report templates

**Story:** As a reviewer reading the HTML report in a browser, I want the company logo at the top and
a list of steps I can click, so that I can find step 37 without scrolling.

## Acceptance criteria
- [x] Given a readable logo, when I export HTML, then the logo is embedded (base64 `data:` URI) at the top, so the file still opens offline
- [x] Given `table_of_contents` on and 3 steps, when I export HTML, then a `<nav>` lists 3 links `#step-1`..`#step-3` and each step `<section>` has that id
- [x] Given a caption containing `<script>`, when it appears in the contents list, then it is escaped
- [x] Given `table_of_contents` on and 0 steps, when I export HTML, then no empty `<nav>` is written
- [x] Given a missing logo path, when I export HTML, then the export succeeds without an `<img>` for the logo
- [x] Given `cover_page` on and `steps_per_page` 2, when I export HTML, then the page is the same as with them off (they don't apply to web pages; see ADR 0001)
- [x] ruff, ruff format, mypy, pytest pass

## Files to read
- CLAUDE.md, docs/adr/0001-report-layout-and-logo.md
- src/snapdoc/export/html_export.py
- src/snapdoc/export/common.py (`logo_file`, `step_heading`)
- tests/test_export_html.py

## Files to change
- src/snapdoc/export/html_export.py
- tests/test_export_html.py

## Steps
1. Embed the logo like `_img_tag` does, with the right MIME type (`image/png` or `image/jpeg`).
2. Add `id="step-N"` to each section; build the `<nav>` from `step_heading`, all text through `escape`.
3. Logo height from `template.logo_height_in` (CSS, in inches is fine for print; px for screen).

## Tests to add
- `tests/test_export_html.py`: `test_logo_embedded_as_data_uri`, `test_contents_links_match_sections`,
  `test_contents_escapes_caption`, `test_no_contents_without_steps`, `test_missing_logo_still_exports`,
  `test_cover_and_pairs_ignored`.

## Ready-to-paste prompt
```
Do card 31 (docs/tasks/31-html-logo-contents.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/31-html-logo-contents.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: HTML logo and contents (card 31)".
```
