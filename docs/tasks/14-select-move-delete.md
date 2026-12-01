# 14 · Select, move and delete a shape

**Why:** Mistakes must be fixable without starting over.

**Size:** M  ·  **Depends on:** card 12, card 13

## Files to read
- CLAUDE.md
- core/annotations.py
- gui/preview.py
- core/viewport.py

## Files to change
- core/annotations.py (`hit_test(shapes, point, tolerance)`)
- gui/preview.py (Select tool: click, drag, Delete key, selection handles)
- tests/test_annotations.py

## Steps
1. `hit_test` returns the top-most shape: inside for filled kinds/badge/text, near the outline or segment for rect/ellipse/line/arrow (distance ≤ tolerance in image px).
2. Select tool: click selects (dashed bounding box), drag moves (`moved`), Delete/Backspace removes the selected shape (not the step!). Esc deselects.
3. Make sure the step-list Delete shortcut doesn't fire while the preview has focus and a shape is selected.

## Acceptance criteria
- [ ] Every kind can be selected, moved and deleted
- [ ] Deleting a shape never deletes a step
- [ ] Changes are auto-saved
- [ ] `pytest -q` passes

## Tests to add
- hit_test: inside/outside/edge cases for each kind; top-most wins on overlap.

## Ready-to-paste prompt
```
Work on docs/tasks/14-select-move-delete.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 14: Select, move and delete a shape".
```
