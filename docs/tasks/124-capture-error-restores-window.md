# 124 · A failed capture never leaves SnapDoc hidden

role: frontend
depends: —
size: S

**Story:** As a tester, I want SnapDoc to come back with a message if a capture fails, so that I don't have to kill the app mid-test.

**Why:** Bug B5, reproduced by forcing an error: `CaptureFlow._grab` catches only `CaptureError`, so anything else leaves the window hidden and `busy` stays true.

## Acceptance criteria
- [x] Given any error while grabbing (full, repeat, window, region), then the window comes back and a message says the capture failed.
- [x] Given that error, then the next capture works.
- [x] Given that error, then the details are in the log, and the message shows no stack trace.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py (`_grab`, `_on_region`, `_finish`)
- tests/test_capture_flow.py

## Files to change
- src/snapdoc/gui/capture_flow.py
- tests/test_capture_flow.py

## Tests to add
- `test_unexpected_error_restores_window` (each mode), `test_capture_works_after_error`. Monkeypatch `QMessageBox` (a real one hangs the run).

## Ready-to-paste prompt
```
Do card 124 (docs/tasks/124-capture-error-restores-window.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/124-capture-error-restores-window.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: a failed capture brings the window back (card 124)".
```
