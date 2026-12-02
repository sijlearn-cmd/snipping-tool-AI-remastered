# 21 · Auto-capture on each click (recorder mode)

**Why:** Hands-free recording of a whole flow; replaces the retired Windows Steps Recorder.

**Status:** done

**Size:** M  ·  **Depends on:** card 19, card 20  ·  **Roadmap item:** Auto-capture on click

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/geometry.py — `screen_to_image`
- src/snapdoc/captioning.py

## Files to change
- src/snapdoc/recorder.py (new, no Qt: debounce and filter rules)
- src/snapdoc/gui/recorder_flow.py (new: pynput mouse listener → Qt signal → grab)
- src/snapdoc/gui/main_window.py (Record button, F8 toggle, red recording indicator)

## Steps
1. Each left click outside SnapDoc: wait ~300 ms for the app to react, grab the clicked monitor, add a step with a ClickMarker and the auto caption "Click in <window title>".
2. Ignore clicks within 700 ms of the last capture and clicks on SnapDoc's own window.
3. F8 starts/stops; the status bar shows a red dot and step count.
4. `gui/main_window.py` has one job, wiring: put new handler logic in the `gui/*_flow.py` module for that job (capture → `capture_flow.py`, step edits → `step_flow.py`, or a new one) and keep only the `ActionSpec` + one-line mapping in main_window.

## Acceptance criteria
- [x] 5 clicks give 5 steps with markers at the click points
- [x] Clicks on SnapDoc add nothing
- [x] F8 toggles reliably
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_recorder.py`: debounce timing, own-window filter, monitor-from-point.

## Ready-to-paste prompt
```
Work on docs/tasks/21-auto-capture-on-click.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/21-auto-capture-on-click.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
