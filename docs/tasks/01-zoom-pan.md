# 01 · Zoom and pan in the preview

**Why:** Testers need to check small text in big screenshots, and draw marks precisely, without exporting first.

**Status:** done  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Modern UI

## Files to read
- CLAUDE.md
- src/snapdoc/gui/preview.py
- src/snapdoc/geometry.py (the `Rect` class only)
- src/snapdoc/gui/step_editor.py — `__init__` layout only

## Files to change
- src/snapdoc/viewport.py (new, no Qt: zoom/pan maths)
- src/snapdoc/gui/preview.py
- src/snapdoc/gui/step_editor.py (zoom bar under the preview)

## Steps
1. `viewport.py`: `Viewport(img_w, img_h, view_w, view_h)` with `zoom`, `offset`, `fit()`, `actual()` (100%), `zoom_at(factor, anchor)` that keeps the point under the cursor still, `pan(dx, dy)`, zoom clamped to 10–800%, and `view_to_image(x, y)` / `image_to_view(x, y)`.
2. Make `Preview.image_rect`, `to_image` and `to_widget` use the Viewport, so the markup tools keep landing in the right place at any zoom.
3. Ctrl+scroll zooms around the mouse; middle-drag (or left-drag when no tool is active) pans; double-click toggles Fit/100%. Keys: Ctrl+= / Ctrl+- / Ctrl+0 (fit) / Ctrl+1 (100%).
4. Zoom bar in StepEditor: − , zoom % , + , Fit, 100%. Changing step resets to Fit.

## Acceptance criteria
- [x] Ctrl+scroll zooms around the cursor; +/−, Fit and 100% work
- [x] Box/Highlight drawn at 300% land exactly where dragged
- [x] You can't pan the image fully out of view
- [x] No Qt import in `viewport.py` (test_architecture passes)
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_viewport.py`: fit for wide/tall images, `zoom_at` keeps the anchor fixed, clamping, view↔image round trip.
- `tests/test_gui_tools.py`: a drag at 200% zoom creates a Box with the expected screenshot coordinates.

## Ready-to-paste prompt
```
Work on docs/tasks/01-zoom-pan.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
