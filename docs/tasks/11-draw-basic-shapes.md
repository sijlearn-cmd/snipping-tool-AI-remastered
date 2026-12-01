# 11 · Draw rectangle, ellipse, arrow and line on the preview

**Why:** The core annotation feature testers will use most.

**Size:** M  ·  **Depends on:** card 05, card 09, card 10

## Files to read
- CLAUDE.md
- gui/preview.py
- core/annotations.py
- core/viewport.py
- gui/annotation_tools.py — signals only

## Files to change
- gui/preview.py (mouse handling for drawing)
- gui/main_window.py (connect toolbar → preview, save session on shape added)
- core/annotations.py (factory `make_shape(kind, p1, p2, colour, width)`)
- tests/test_annotations.py

## Steps
1. When a drawing tool is active: press→drag→release creates a shape; show a live outline while dragging (Qt painter, view coords).
2. Convert view points to image pixels with `Viewport.view_to_image`; on release append the shape to the current step and auto-save.
3. Shift constrains: square/circle; lines/arrows snap to 45°. Esc cancels the shape. Ignore tiny drags (<3 px).
4. Preview re-renders via core.render after each change.

## Acceptance criteria
- [ ] All four shapes can be drawn at any zoom level and land in the right place
- [ ] Shapes persist after reopening the session
- [ ] Export shows them
- [ ] `pytest -q` passes

## Tests to add
- `make_shape` tests: normalised rect from any drag direction; Shift-constraint helpers.

## Ready-to-paste prompt
```
Work on docs/tasks/11-draw-basic-shapes.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 11: Draw rectangle, ellipse, arrow and line on the preview".
```
