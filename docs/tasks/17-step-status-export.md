# 17 · Step status in Word/PDF plus a results summary

**Why:** A lead can sign off at a glance (second half of "Step status and notes").

**Status:** done  ·  **Size:** M  ·  **Depends on:** card 16  ·  **Roadmap item:** Step status and notes

## Files to read
- CLAUDE.md
- src/snapdoc/export/common.py
- src/snapdoc/export/docx_export.py — step heading part
- src/snapdoc/export/pdf_export.py — step heading part

## Files to change
- src/snapdoc/export/common.py (`status_summary(steps)`, rows for Test case ID and Result)
- src/snapdoc/export/docx_export.py
- src/snapdoc/export/pdf_export.py
- src/snapdoc/export/templates.py (`status_pass` / `status_fail` / `status_blocked` colours; step 2 allows it)

## Steps
1. Under each step heading: a coloured PASS/FAIL/BLOCKED label, then "Expected: …" / "Actual: …" when filled in.
2. Summary: "Result: 4 passed, 1 failed, 0 blocked" when any status is set. Colours come from the template (rule 4), adding template fields if needed.
3. With no statuses, reports look exactly as before.

## Acceptance criteria
- [x] Status, expected and actual appear in both formats
- [x] Summary counts are right
- [x] Reports without statuses are unchanged
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_export_docx.py` and `tests/test_export_pdf.py`: text present only when set; summary counts.

## Ready-to-paste prompt
```
Work on docs/tasks/17-step-status-export.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
