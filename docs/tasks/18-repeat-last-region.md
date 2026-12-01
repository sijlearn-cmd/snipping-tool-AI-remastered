# 18 · Repeat last region

**Why:** Consistent framing across many steps of the same screen area.

**Size:** S  ·  **Depends on:** card 03

## Files to read
- CLAUDE.md
- gui/main_window.py — `start_capture`, `_do_capture`, `_finish_capture`
- gui/region_selector.py — the selected-rect output

## Files to change
- gui/main_window.py (remember last rect, new action + Shift+F10)
- core/capture.py (`grab_rect(rect)` if not already there)

## Steps
1. Store the last region (in screen pixels) in QSettings after each region capture.
2. 'Repeat region (Shift+F10)' captures that rect directly, no selector. Disabled until a region exists.
3. Clamp the rect to the current screen bounds.

## Acceptance criteria
- [ ] Shift+F10 captures the same area as the previous region capture
- [ ] Works after restart
- [ ] Disabled when no region saved
- [ ] `pytest -q` passes

## Tests to add
- Unit test rect clamping helper in core/capture.py.

## Ready-to-paste prompt
```
Work on docs/tasks/18-repeat-last-region.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 18: Repeat last region".
```
