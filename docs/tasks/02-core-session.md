# 02 · Move the step model and session load/save into core/

**Why:** Session logic is buried in MainWindow; pulling it into Qt-free code makes it testable and lets later cards add annotations to session.json safely.

**Size:** M  ·  **Depends on:** card 01

## Files to read
- CLAUDE.md
- app.py — `MainWindow.__init__`, `add_image`, `new_session`, `load_session`, `save_session` only
- report.py lines 1-50
- tests/test_session_format.py

## Files to change
- core/__init__.py, core/settings.py (new: ReportSettings)
- core/session.py (new)
- report.py (import Step/ReportSettings from core, keep names exported)
- app.py (call core.session)
- tests/test_core_session.py (new)

## Steps
1. Move `ReportSettings` to core/settings.py and `Step` to core/session.py; `report.py` re-imports both so old imports keep working.
2. core/session.py: `@dataclass Session(dir: Path, settings, steps: list[Step])`; `new_session(base_dir) -> Session`; `load_session(dir) -> Session` (skips missing files, like today); `save_session(session)` (atomic write via .tmp, same JSON as today); `add_image(session, pil_img, caption='', captured_at=None) -> Step` (writes the PNG with today's naming).
3. In app.py, MainWindow keeps its `sid -> Step` dict and list widget, but delegates reading/writing JSON and PNG files to core.session. Error dialogs stay in app.py.
4. core/ must not import PySide6.

## Acceptance criteria
- [ ] App behaves exactly as before (capture, reorder, caption, reopen last session)
- [ ] `grep -r PySide6 core/` finds nothing
- [ ] Card 01 tests still pass unchanged
- [ ] Old session.json files load
- [ ] `pytest -q` passes

## Tests to add
- test_core_session.py: new→add 2 images→save→load gives same captions/order; missing PNG is skipped; settings round-trip; corrupt JSON raises a clear error.

## Ready-to-paste prompt
```
Work on docs/tasks/02-core-session.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 02: Move the step model and session load/save into core/".
```
