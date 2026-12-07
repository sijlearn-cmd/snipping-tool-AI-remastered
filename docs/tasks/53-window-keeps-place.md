# 53 · Window keeps its place, size and state after a capture

role: frontend
depends: —
size: S

**Story:** As a tester capturing 10-50 steps, I want SnapDoc to come back to the same place, size and state after
each capture, so that I don't have to move or re-snap it every time.
**Role:** frontend · **Size:** S · **Depends on:** — · **Type:** bug · **Roadmap item:** — (bug: window moves after a capture)

**Why:** `CaptureFlow.start` hides the window (correct: it must not be in the screenshot), then `_finish` brings it
back with `showNormal()`. On Windows that is `SW_SHOWNORMAL`, which "restores" a maximized or snapped window to
its old normal rectangle, so it jumps. Measured offscreen: maximized before = True, after = False. Every mode goes
through `_finish` (region, full, window, repeat, cancel). Full requirement:
[UI_FIX_REQUIREMENTS.md R4](../UI_FIX_REQUIREMENTS.md#r4-snapdoc-stays-where-it-was-after-a-capture).

## Acceptance criteria
- [ ] Given a normal window at a set position and size, when a region capture finishes, then position, size and screen are unchanged
- [ ] Given a **maximized** window, when any capture finishes (full, region, repeat, window), then it is still maximized
- [ ] Given the user cancels a region capture (Esc), then the same rules hold
- [ ] Given a capture error (message box), when it is dismissed, then the window is back in its original place and state
- [ ] Given the window was **minimized** and the capture came from a global hotkey, then it stays minimized and beeps (unchanged)
- [ ] Given the saved position is now off-screen (monitor unplugged), then the window comes back fully on a connected screen (`restoreGeometry` checks this)
- [ ] Owner's manual check on Windows (write it in the PR's test plan): snap SnapDoc to half the screen (Win + ←), press F10, select a region; SnapDoc stays snapped in the same place
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R4 only)
- src/snapdoc/gui/capture_flow.py
- tests/test_gui.py (the `fake_capture` and `no_dialogs` fixtures and `test_region_is_remembered_and_repeat_uses_it` only)

## Files to change
- src/snapdoc/gui/capture_flow.py
- tests/test_capture_flow.py (new; no test covers `CaptureFlow` directly today)

## Steps
1. Write the maximized test first; it fails today.
2. In `start()`, before `hide()`, save `window.saveGeometry()` and `window.windowState()`.
3. In `_finish()`, put them back (`restoreGeometry`, then the saved state) and use `show()` instead of `showNormal()`;
   keep `raise_()` and `activateWindow()`. Leave the minimized-from-hotkey path as it is.
4. Copy the small fakes you need from `tests/test_gui.py`'s fixtures into the new test file (don't import from another test file).

## Tests to add
- `tests/test_capture_flow.py`: `test_normal_window_keeps_geometry`, `test_maximized_window_stays_maximized` (parametrised over
  full, region, repeat, window), `test_cancelled_region_restores_window`, `test_error_restores_window`,
  `test_minimized_hotkey_capture_stays_minimized`.

## Ready-to-paste prompt
```
Do card 53 (docs/tasks/53-window-keeps-place.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/53-window-keeps-place.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: SnapDoc keeps its place and size after a capture (card 53)".
```
