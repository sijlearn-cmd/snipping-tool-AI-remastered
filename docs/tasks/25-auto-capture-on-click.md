# 25 · Auto-capture on each click (step recorder mode)

**Why:** Hands-free recording of a whole flow; fills the gap left by Microsoft Steps Recorder.

**Size:** M  ·  **Depends on:** card 23, card 24

## Files to read
- CLAUDE.md
- gui/main_window.py — `_setup_hotkeys`, `start_capture`, `_do_capture`
- core/session.py — click-marker helper
- core/captioning.py

## Files to change
- gui/recorder.py (new: pynput mouse listener → Qt signal, debounced)
- core/recorder_logic.py (new: debounce/ignore rules, pure Python)
- gui/main_window.py (Record button + F8 toggle, red 'Recording' indicator)
- tests/test_recorder_logic.py

## Steps
1. Record mode: each left click (outside SnapDoc's own window) → wait ~300 ms for the UI to react → full-screen grab of the clicked monitor → add step with click marker + auto caption ('Click in <window title>').
2. Debounce: ignore clicks within 700 ms of the last capture; ignore clicks inside SnapDoc.
3. F8 starts/stops; tray/status shows a red dot and step count. Stop on Esc ×2 too.

## Acceptance criteria
- [ ] Recording 5 clicks gives 5 steps with markers at the click points
- [ ] Clicking SnapDoc's own window adds nothing
- [ ] F8 toggles reliably
- [ ] `pytest -q` passes

## Tests to add
- test_recorder_logic.py: debounce timing, self-window filter, monitor-from-point selection.

## Ready-to-paste prompt
```
Work on docs/tasks/25-auto-capture-on-click.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 25: Auto-capture on each click (step recorder mode)".
```
