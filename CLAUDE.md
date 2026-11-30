# CLAUDE.md

## Project
SnapDoc is a desktop screen-capture tool (Python 3.11+, PySide6). Testers capture screenshots
step by step, caption and reorder them, and export a Word (.docx) or PDF evidence report with
header, footer, page numbers and an optional watermark. The owner runs it on their own Windows PC;
cloud sessions edit, test and push only.

Where things live (open only the file the task needs):
| Area | File |
|---|---|
| Data classes `Step`, `ReportSettings` | `src/snapdoc/model.py` |
| Session save/load, autosave, PNG storage | `src/snapdoc/session.py` |
| Screen grab + OS permission errors | `src/snapdoc/capture.py` |
| Region/DPI math (pure, no Qt) | `src/snapdoc/geometry.py` |
| Shared export helpers | `src/snapdoc/export/common.py` |
| Word / PDF export | `src/snapdoc/export/docx_export.py`, `pdf_export.py` |
| Folder → report CLI | `src/snapdoc/cli.py` (root `report_from_folder.py` is a shim) |
| Main window (toolbar, list, settings form) | `src/snapdoc/gui/main_window.py` |
| Region overlay, preview, Qt helpers | `src/snapdoc/gui/region_selector.py`, `preview.py`, `qt_utils.py` |
| Tests (one file per module) | `tests/test_<module>.py`, fixtures in `tests/conftest.py` |
| CI / packaging / sample report | `.github/workflows/tests.yml`, `packaging/snapdoc.spec`, `scripts/make_sample_report.py` |

Rules of the design: nothing outside `gui/` imports Qt (enforced by `tests/test_architecture.py`).
New export formats go in `export/` and are registered in `export/__init__.py:EXPORTERS`.

Commands (after `pip install -e ".[dev]"`):
- Run app: `snapdoc` (or `python -m snapdoc`; launchers `run_windows.bat`, `run_mac.command`)
- Tests: `QT_QPA_PLATFORM=offscreen pytest -q`
- Lint: `ruff check .`
- Sample report: `python scripts/make_sample_report.py sample-report`
- Windows exe: `pyinstaller packaging/snapdoc.spec`

Gotchas:
- Linux containers need `libegl1 libxkbcommon0 libgl1` for Qt offscreen.
- GUI tests: a modal `QMessageBox` hangs the run; monkeypatch it or avoid the code path.
- `run_windows.bat` must keep CRLF line endings (`.gitattributes` marks it `-text`).
- Region capture uses one overlay per screen; selection can't span two monitors.

## Session rules (follow in every session)
- One roadmap item or one bug per session. Read ROADMAP.md first, then work on the item I name,
  or the top unchecked item if I don't name one.
- Only open the files the task needs; use the folder layout above instead of exploring the whole repo.
- Make small, targeted edits, not full-file rewrites.
- Run ruff and pytest before every push, and add or update tests for every change.
- Work in small commits on a branch and open a pull request; never push directly to main.
- Keep progress messages short. End with a 3-5 line summary: what changed, how to try it, what's next.
- When done, tick the item in ROADMAP.md, add anything new about the project to this file
  (briefly), and add new concepts to LEARNING.md.
- If something is blocked (package install, no display, push or CI permissions), stop and tell me
  exactly what's blocked instead of working around it.

## Learning
The owner is learning. In every session, explain changes in beginner-friendly terms and update
LEARNING.md when adding new concepts.
