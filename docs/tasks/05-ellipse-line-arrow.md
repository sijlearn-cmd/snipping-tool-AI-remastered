# 05 · Ellipse, line and arrow marks

**Why:** Box and Highlight exist (0.3.0); arrows and circles are the most-requested ways to point at something.

**Status:** done  ·  **Size:** M  ·  **Depends on:** —  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md — recipe "Add an annotation type"
- src/snapdoc/imaging/annotations.py
- src/snapdoc/gui/tools.py

## Files to change
- src/snapdoc/imaging/annotations.py (`Ellipse`, `Line`, `Arrow`)
- src/snapdoc/gui/tools.py (`LineTool` for two-point shapes; Ellipse uses `RectTool`)
- src/snapdoc/gui/preview.py (live outline for line/arrow while dragging)

## Steps
1. `Ellipse(x, y, w, h, color, width)`; `Line(x1, y1, x2, y2, color, width)`; `Arrow` = Line plus a filled triangle head sized from `width`.
2. `LineTool` mirrors RectTool's press/move/release, ignoring drags shorter than `MIN_DRAG_PX`. Shift snaps to 45°.
3. Add the three tools to `default_tools()`; the editor makes buttons automatically.

## Acceptance criteria
- [x] All three can be drawn, saved, reopened and exported
- [x] Old sessions still load
- [x] The arrow head points to where the drag ended
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_imaging.py`: save/load round trip for each kind; pixel checks (arrow tip pixel coloured, centre of ellipse untouched).
- `tests/test_gui_tools.py`: LineTool returns None for tiny drags; Shift snapping.

## Ready-to-paste prompt
```
Work on docs/tasks/05-ellipse-line-arrow.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
