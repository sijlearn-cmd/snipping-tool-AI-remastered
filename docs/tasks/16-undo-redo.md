# 16 · Undo / redo for annotations

**Why:** Ctrl+Z is expected in any editor.

**Size:** M  ·  **Depends on:** card 14

## Files to read
- CLAUDE.md
- core/annotations.py
- gui/preview.py — places that add/move/delete/restyle shapes

## Files to change
- core/history.py (new: per-step undo stack of annotation snapshots)
- gui/preview.py / gui/main_window.py (Ctrl+Z, Ctrl+Y / Ctrl+Shift+Z, toolbar buttons)
- tests/test_history.py (new)

## Steps
1. `History` keeps a list of deep-copied `list[Shape]` snapshots per step id, max 100; `push(state)`, `undo() -> state|None`, `redo()`, `can_undo/can_redo`; pushing clears the redo branch.
2. Every shape add/move/delete/restyle pushes a snapshot first.
3. Undo/redo buttons are enabled/disabled from `can_undo/can_redo`. History is in memory only (not saved).

## Acceptance criteria
- [ ] Draw 3 shapes → Ctrl+Z ×2 → 1 shape; Ctrl+Y → 2 shapes
- [ ] A new edit after undo clears redo
- [ ] Switching steps keeps each step's own history
- [ ] `pytest -q` passes

## Tests to add
- test_history.py: push/undo/redo order, redo cleared, max size, snapshots are copies.

## Ready-to-paste prompt
```
Work on docs/tasks/16-undo-redo.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 16: Undo / redo for annotations".
```
