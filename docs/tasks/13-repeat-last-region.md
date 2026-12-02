# 13 · Repeat last region

**Why:** Consistent framing across many steps of the same screen area.

**Status:** done  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Faster capture

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/region_selector.py — what `selected` emits
- src/snapdoc/capture.py

## Files to change
- src/snapdoc/gui/region_selector.py (also emit the selected rectangle in physical screen pixels)
- src/snapdoc/gui/capture_flow.py (remember it in QSettings; mode "repeat"; Shift+F10)
- src/snapdoc/capture.py (`grab_rect`, if card 12 isn't done yet)
- src/snapdoc/gui/main_window.py (button, disabled until a region exists)

## Steps
1. After a region capture, store its rectangle (and monitor) in QSettings.
2. "Repeat region" grabs that rectangle directly, with no overlay; clamp it if the screen layout changed.
3. `gui/main_window.py` has one job, wiring: put new handler logic in the `gui/*_flow.py` module for that job (capture → `capture_flow.py`, step edits → `step_flow.py`, or a new one) and keep only the `ActionSpec` + one-line mapping in main_window.

## Acceptance criteria
- [x] Shift+F10 captures the same area as the previous region capture
- [x] Works after restart
- [x] Disabled until a region has been captured
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_capture.py`: clamping; `tests/test_gui.py`: repeat uses the stored rect (monkeypatch `grab_rect`).

## Ready-to-paste prompt
```
Work on docs/tasks/13-repeat-last-region.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/13-repeat-last-region.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
