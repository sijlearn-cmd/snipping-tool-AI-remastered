# 05 · Zoom and pan in the preview

**Why:** Testers need to check small text in big screenshots without exporting first.

**Size:** S  ·  **Depends on:** card 03

## Files to read
- CLAUDE.md
- gui/preview.py
- gui/main_window.py — only `_build_body` (the middle column)

## Files to change
- core/viewport.py (new: zoom math)
- gui/preview.py
- gui/main_window.py (zoom buttons under the preview)
- tests/test_viewport.py (new)

## Steps
1. core/viewport.py: `Viewport(img_w, img_h, view_w, view_h)` with `zoom`, `offset`, `fit()`, `actual()` (100%), `zoom_at(factor, anchor_point)` keeping the point under the cursor fixed, `pan(dx, dy)`, clamped to 10%–800%, and `view_to_image(pt)` / `image_to_view(pt)`. Later annotation cards use these conversions.
2. Preview: Ctrl+scroll zooms around the mouse; drag with left button (or space+drag later) pans when zoomed in; double-click toggles Fit/100%.
3. Small bar under the preview: − , zoom % label, + , Fit, 100%. Keys: Ctrl+= / Ctrl+- / Ctrl+0 (fit) / Ctrl+1 (100%).
4. Switching steps resets to Fit. Watermark overlay still drawn.

## Acceptance criteria
- [ ] Ctrl+scroll zooms around the cursor
- [ ] +/− buttons and % label work
- [ ] Fit and 100% work
- [ ] Dragging pans and can't scroll the image fully out of view
- [ ] Viewport tests pass
- [ ] `pytest -q` passes

## Tests to add
- test_viewport.py: fit scale for wide/tall images; zoom_at keeps anchor fixed; clamp limits; view↔image round-trip.

## Ready-to-paste prompt
```
Work on docs/tasks/05-zoom-pan.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 05: Zoom and pan in the preview".
```
