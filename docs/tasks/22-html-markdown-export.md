# 22 · HTML and Markdown export

**Why:** Share evidence in a browser, wiki, Jira or pull request without Word.

**Status:** done  ·  **Size:** M  ·  **Depends on:** —  ·  **Roadmap item:** Export to HTML and JSON

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md — recipe "Add an export format"
- src/snapdoc/export/__init__.py
- src/snapdoc/export/common.py

## Files to change
- src/snapdoc/export/html_export.py (new: one self-contained .html, images base64-embedded)
- src/snapdoc/export/markdown_export.py (new: .md + an images/ folder)
- src/snapdoc/export/__init__.py (register both in EXPORTERS)
- src/snapdoc/gui/main_window.py (Export HTML / Export Markdown buttons)
- src/snapdoc/gui/export_flow.py (file extension + save-dialog filter for the two formats; added during the session)

## Steps
1. Use `common.prepared_images` and `common.info_rows` so marks and the summary match Word/PDF.
2. HTML: inline CSS, `html.escape` on all user text, watermark as a faint overlay. Markdown: `![Step 1](images/step_01.png)`.
3. JSON export (also on the roadmap) can follow the same pattern later.

## Acceptance criteria
- [x] HTML opens offline with all images
- [x] Markdown shows images on GitHub
- [x] `<script>` in a caption is escaped
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_export_html.py`, `tests/test_export_markdown.py`: file exists, captions present, escaping, image count.

## Ready-to-paste prompt
```
Work on docs/tasks/22-html-markdown-export.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
