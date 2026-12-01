# 20 · Crop / trim a step (non-destructive)

**Why:** Remove noise like the taskbar after capture.

**Size:** S  ·  **Depends on:** card 09, card 11

## Files to read
- CLAUDE.md
- core/annotations.py, core/session.py — Step fields
- core/render.py
- gui/preview.py

## Files to change
- core/session.py (Step.crop: [x0,y0,x1,y1] | None, saved in session.json)
- core/render.py (apply crop last, offsetting nothing — shapes stay in original coords)
- gui/preview.py (Crop tool: drag rect, Enter to apply, 'Reset crop')
- tests/test_render.py

## Steps
1. Crop is stored, never applied to the PNG on disk.
2. render(): draw shapes on full image, then crop. Preview shows cropped result.
3. Missing `crop` key = no crop (backwards compatible).

## Acceptance criteria
- [ ] Crop changes preview and export
- [ ] Reset crop restores full image
- [ ] Original PNG unchanged; old sessions load
- [ ] `pytest -q` passes

## Tests to add
- Render test: output size equals crop size; shape inside crop still visible.

## Ready-to-paste prompt
```
Work on docs/tasks/20-crop-step.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 20: Crop / trim a step (non-destructive)".
```
