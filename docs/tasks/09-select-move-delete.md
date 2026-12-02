# 09 · Select, move and delete one mark

**Why:** Today the only fix is "Clear marks" (all of them); testers need to fix one mistake.

**Size:** M  ·  **Depends on:** card 07, card 08  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- src/snapdoc/imaging/annotations.py
- src/snapdoc/document.py — annotation methods
- src/snapdoc/gui/preview.py
- src/snapdoc/gui/tools.py

## Files to change
- src/snapdoc/imaging/hit.py (new, no Qt: `hit_test`, `bounds`, `moved`)
- src/snapdoc/document.py (`move_annotation`, `remove_annotation`)
- src/snapdoc/gui/tools.py (`SelectTool`)
- src/snapdoc/gui/preview.py (dashed selection outline, Delete key)

## Steps
1. `hit_test(annotations, x, y, tolerance)` returns the index of the top-most hit: inside for filled marks (highlight, badge, text, redact), near the outline or line for box/ellipse/line/arrow.
2. `moved(annotation, dx, dy)` returns a copy (`dataclasses.replace`).
3. Select tool: click selects, drag moves, Delete/Backspace removes the selected mark (never the step), Esc deselects. Every change goes through `Document` (design rule 2) and autosaves.

## Acceptance criteria
- [ ] Every mark kind can be selected, moved and deleted
- [x] Deleting a mark never deletes a step
- [ ] Changes survive reopening the session (Document level tested; needs the window wiring, see changes/09-select-move-delete.md)
- [ ] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_imaging.py` (or new `tests/test_hit.py`): inside/outside/edge for each kind; top-most wins.
- `tests/test_document.py`: move/remove annotation.

## Ready-to-paste prompt
```
Work on docs/tasks/09-select-move-delete.md (SnapDoc). Follow CLAUDE.md's session rules.
Read only CLAUDE.md and the files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/09-select-move-delete.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
