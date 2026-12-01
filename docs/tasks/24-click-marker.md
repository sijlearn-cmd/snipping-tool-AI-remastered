# 24 · Click-location marker

**Why:** Shows exactly where the tester clicked, like Steps Recorder's green box.

**Size:** S  ·  **Depends on:** card 09

## Files to read
- CLAUDE.md
- core/annotations.py
- core/render.py

## Files to change
- core/annotations.py (kind 'click': point + radius)
- core/render.py (ring + dot)
- core/session.py (helper to add a click marker in image coords from screen coords + capture origin)
- tests/test_render.py

## Steps
1. Marker is a normal annotation (selectable, deletable, undoable) so testers can remove it.
2. Helper converts screen coords → image coords using the monitor/region origin of the capture.
3. Not wired to any capture yet; card 25 uses it.

## Acceptance criteria
- [ ] A click shape renders as a visible ring
- [ ] Screen→image conversion correct for region and multi-monitor captures
- [ ] `pytest -q` passes

## Tests to add
- Coordinate conversion tests with offsets/negative monitor origins; render pixel test.

## Ready-to-paste prompt
```
Work on docs/tasks/24-click-marker.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 24: Click-location marker".
```
