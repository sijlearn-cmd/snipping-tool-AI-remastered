# 04 · Move export and capture code into core/ (keep shims)

**Why:** Finishes the core/ layer so annotation rendering can hook into export.

**Size:** S  ·  **Depends on:** card 02

## Files to read
- CLAUDE.md
- report.py (outline)
- capture.py
- report_from_folder.py

## Files to change
- core/export/__init__.py, core/export/docx.py, core/export/pdf.py (new)
- core/capture.py (new)
- report.py, capture.py (become 3-line re-export shims)
- gui/main_window.py (import from core)

## Steps
1. Move `export_docx` + helpers to core/export/docx.py and `export_pdf` to core/export/pdf.py; shared `_info_rows` to core/export/__init__.py.
2. Move capture.py into core/capture.py.
3. report.py: `from core.export import export_docx, export_pdf`; `from core.session import Step`; `from core.settings import ReportSettings`. capture.py: `from core.capture import *`.
4. report_from_folder.py and samples/make_sample.py must keep working unchanged.

## Acceptance criteria
- [ ] All card 01 tests pass without edits
- [ ] `python samples/make_sample.py` still produces both reports
- [ ] No Qt import under core/
- [ ] `pytest -q` passes

## Tests to add
- Add one test importing via the old names (`import report, capture`) to guard the shims.

## Ready-to-paste prompt
```
Work on docs/tasks/04-core-export-capture.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 04: Move export and capture code into core/ (keep shims)".
```
