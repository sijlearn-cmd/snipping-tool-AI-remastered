# 26 · HTML and Markdown export

**Why:** Paste evidence into a wiki, Jira or pull request without Word.

**Size:** S  ·  **Depends on:** card 09

## Files to read
- CLAUDE.md
- core/export/__init__.py
- core/export/pdf.py (to mirror structure)
- core/render.py — signature

## Files to change
- core/export/html.py (new: single self-contained .html with base64 images)
- core/export/markdown.py (new: .md + images/ folder)
- gui/main_window.py (Export menu: Word, PDF, HTML, Markdown)
- tests/test_export_web.py

## Steps
1. Both include title, info rows, numbered steps, captions, timestamps (if enabled) and rendered (annotated) images.
2. HTML: inline CSS, escapes all user text, watermark as a faint fixed overlay.
3. Markdown: `![Step 1](images/step_01.png)` relative paths.

## Acceptance criteria
- [ ] Exported HTML opens offline with all images
- [ ] Markdown renders on GitHub with images
- [ ] User text is escaped (no raw HTML injection)
- [ ] `pytest -q` passes

## Tests to add
- Tests: file exists, contains captions, `<script>` in a caption is escaped, image count matches steps.

## Ready-to-paste prompt
```
Work on docs/tasks/26-html-markdown-export.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 26: HTML and Markdown export".
```
