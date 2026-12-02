# 26 · Duplicate a step; replace a step's image

**Why:** Fix a bad capture without losing the caption, notes, marks and position.

**Status:** done  ·  **Role:** backend + frontend  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Duplicate a step; replace a step's image

## Files to read
- CLAUDE.md, src/snapdoc/document.py (`add_image`, `remove`, `move`), src/snapdoc/session.py (PNG storage)

## Files to change
- src/snapdoc/document.py, src/snapdoc/gui/step_flow.py, src/snapdoc/gui/main_window.py (toolbar/menu entry), tests/test_document.py

## Steps
1. `Document.duplicate(step_id)` inserts a copy (new id, same caption/extra/annotations/operations, copied PNG) right after the original.
2. `Document.replace_image(step_id, img)` swaps the PNG; keeps caption/notes; clears marks (their pixels no longer apply) unless the size matches.
3. Wire both in `step_flow.py` (replace = Region capture or file pick); the window only wires.

## Acceptance criteria
- [x] Duplicate appears directly below, edits to the copy don't change the original
- [x] Replace keeps caption, status and notes
- [x] Both survive save + reopen
- [x] ruff, ruff format, mypy, pytest pass; no file over 1000 lines
