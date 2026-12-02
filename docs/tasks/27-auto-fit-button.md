# 27 · "Auto-fit" button: shrink big screenshots to a set width

**Why:** Smaller report files to email. The `Resize` operation exists; only the button is missing.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Auto-fit button

## Files to read
- CLAUDE.md, src/snapdoc/imaging/operations.py (`Resize`), `Document.set_operations`

## Files to change
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` entry), src/snapdoc/gui/step_flow.py, tests/test_gui.py

## Steps
1. Toolbar button "Auto-fit" asks for a width (default 1280) and sets a `Resize` op on every step wider than that; narrower steps are left alone.
2. The screenshot file is never changed (non-destructive); reuse an existing Resize if present.

## Acceptance criteria
- [x] Exported images are at most the chosen width; originals unchanged on disk
- [x] Steps already narrower get no operation
- [x] ruff, ruff format, mypy, pytest pass; no file over 1000 lines
