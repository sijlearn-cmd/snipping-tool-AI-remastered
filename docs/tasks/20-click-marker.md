# 20 · Click-location marker

**Why:** Shows exactly where the tester clicked, like Steps Recorder's green box.

**Status:** done  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Auto-capture on click

## Files to read
- CLAUDE.md
- src/snapdoc/imaging/annotations.py
- src/snapdoc/geometry.py

## Files to change
- src/snapdoc/imaging/annotations.py (`ClickMarker(x, y, radius, color)`: ring + dot)
- src/snapdoc/geometry.py (`screen_to_image(point, monitor_rect, image_size)`)

## Steps
1. The marker is a normal annotation, so testers can select and delete it (card 09).
2. Conversion handles monitors with negative origins and DPI scaling (reuse the existing helpers).

## Acceptance criteria
- [x] The marker renders as a visible ring
- [x] Conversion is right for a second monitor left of the main one
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_geometry.py`: conversion cases; `tests/test_imaging.py`: marker pixels.

## Ready-to-paste prompt
```
Work on docs/tasks/20-click-marker.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
