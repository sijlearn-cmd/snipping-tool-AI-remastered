# 119 · HTML and Markdown reports show each step's result and notes

role: backend
depends: —
size: S

**Story:** As a tester who shares an HTML or Markdown report, I want Pass / Fail / Blocked, Expected and Actual shown on each step, so that readers see what went wrong and not just a total.
**Role:** backend · **Size:** S · **Depends on:** — · **Roadmap item:** — (bug: found in the live app check, 2026-12-28)

**Why (reproduced on 0.3.0):** a step marked Fail with Expected and Actual filled in exports all three to Word, PDF and JSON, but not to HTML or Markdown. Those show only the total ("0 passed, 1 failed"). Neither exporter calls `common.step_status` / `step_notes`.

**How (our own choice; the developer may change details, not the criteria):**
- Same order as Word and PDF: heading, status, Expected, Actual, timestamp, picture. Reuse `common.step_status`, `step_notes` and `status_color`.
- HTML: status in bold, in the template's status colour, always with the word as well as the colour (WCAG 1.4.1, an industry standard). Escape all text; keep line breaks.
- Markdown: `**FAIL**`, then `**Expected:** ...`. `md_text` joins lines, so handle each line separately to keep a pasted log's line breaks.

## Acceptance criteria
- [x] Given a step with Fail, Expected and Actual, when exported to HTML and to Markdown, then all three appear in that step's section.
- [x] Given a step without a result or notes, then its section is the same as today.
- [x] Given a note with several lines, then the lines stay separate in both formats.
- [x] Error case: given a note containing `<script>` or Markdown symbols, then it shows as plain text and nothing runs.
- [ ] Each new test was seen to fail before the fix (say so in the PR). 6 of 8 failed first; the two `test_no_status_step_unchanged` tests guard today's output, so they passed before the fix.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/html_export.py
- src/snapdoc/export/markdown_export.py
- src/snapdoc/export/common.py (`step_status`, `step_notes`, `status_color`)
- tests/test_export_html.py and tests/test_export_markdown.py (`_build` and one test each)

## Files to change
- src/snapdoc/export/html_export.py
- src/snapdoc/export/markdown_export.py
- tests/test_export_html.py
- tests/test_export_markdown.py

## Tests to add
- In both test files: `test_step_status_and_notes`, `test_no_status_step_unchanged`, `test_multiline_note`, `test_note_is_escaped`.

## Ready-to-paste prompt
```
Do card 119 (docs/tasks/119-html-markdown-results.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/119-html-markdown-results.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: HTML and Markdown reports show step results and notes (card 119)".
```
