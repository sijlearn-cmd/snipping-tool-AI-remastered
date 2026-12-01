# 15 · Change colour and stroke width of the selected shape

**Why:** Per-shape colour: fix one arrow's colour in one click without redrawing it.

**Size:** S  ·  **Depends on:** card 10, card 14

## Files to read
- CLAUDE.md
- gui/annotation_tools.py
- gui/preview.py — selection code

## Files to change
- gui/annotation_tools.py (reflect selected shape's colour/width)
- gui/preview.py (apply toolbar changes to selection)
- gui/main_window.py (wiring)

## Steps
1. When a shape is selected, the toolbar shows its colour and width; clicking a swatch or changing width updates that shape (highlight swatches apply to highlight shapes).
2. With nothing selected, toolbar changes only affect the next shape.

## Acceptance criteria
- [ ] Selecting a shape and clicking a swatch recolours it immediately
- [ ] Width changes apply to the selected shape
- [ ] Next new shape uses the current toolbar colour
- [ ] `pytest -q` passes

## Tests to add
- Small core helper `restyled(shape, color=None, width=None)` with a unit test.

## Ready-to-paste prompt
```
Work on docs/tasks/15-shape-style-edit.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 15: Change colour and stroke width of the selected shape".
```
