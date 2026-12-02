# 11 · Undo / redo for marks

**Why:** Ctrl+Z is expected in any editor.

**Size:** M  ·  **Depends on:** card 09  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- src/snapdoc/document.py — annotation methods
- src/snapdoc/gui/step_editor.py

## Files to change
- src/snapdoc/history.py (new, no Qt: per-step snapshot stack)
- src/snapdoc/document.py (record a snapshot before each annotation change; `undo(step_id)`, `redo(step_id)`)
- src/snapdoc/gui/step_editor.py (Ctrl+Z, Ctrl+Y / Ctrl+Shift+Z, two small buttons)

## Steps
1. `History(max=100)`: `push(step_id, annotations)` stores a copy; `undo`/`redo` return the state to restore or None; a push clears the redo list.
2. Covers add, clear, move, delete and restyle of marks. In memory only (not saved). Step delete/reorder undo is a separate roadmap idea.

## Acceptance criteria
- [ ] Draw 3 marks → Ctrl+Z twice → 1 mark; Ctrl+Y → 2
- [ ] A new edit after undo clears redo
- [ ] Each step keeps its own history
- [ ] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_history.py`: order, redo cleared, max size, snapshots are copies.
- `tests/test_document.py`: undo after clear restores all marks.

## Ready-to-paste prompt
```
Work on docs/tasks/11-undo-redo-marks.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/11-undo-redo-marks.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
