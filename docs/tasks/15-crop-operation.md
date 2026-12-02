# 15 · Non-destructive crop

**Status:** done

**Why:** Remove noise like the taskbar after capturing, without touching the original.

**Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Faster capture

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md — recipe "Add an image operation"
- src/snapdoc/imaging/operations.py
- src/snapdoc/gui/tools.py

## Files to change
- src/snapdoc/imaging/operations.py (`Crop(x, y, w, h)` registered in OPERATIONS)
- src/snapdoc/gui/tools.py (Crop tool via `RectTool`, emitting an operation instead of an annotation)
- src/snapdoc/gui/step_editor.py (show the crop as a dashed frame; "Reset crop")
- src/snapdoc/gui/step_flow.py (apply with `doc.set_operations`)

## Steps
1. Order matters: apply Crop before Resize in `apply_all` (or keep Crop first in the list).
2. The editor shows the full image with a dashed crop frame (it renders without operations, so mouse mapping stays 1:1); exports are cropped.

## Acceptance criteria
- [x] The export shows only the cropped area, marks included
- [x] Reset crop restores the full image
- [x] The original PNG is unchanged
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_imaging.py`: output size equals the crop; Crop + Resize order; save/load round trip.

## Ready-to-paste prompt
```
Work on docs/tasks/15-crop-operation.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/15-crop-operation.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
