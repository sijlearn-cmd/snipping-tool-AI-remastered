# 77 · Capture and record use the saved hotkeys

role: frontend
depends: 74, 76
size: M

**Story:** As a tester, I want the capture and record keys to come from my saved choice, so that changing a key in one place changes it everywhere.
**Role:** frontend · **Size:** M · **Depends on:** 74, 76 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G1. Today F9/F10/Shift+F10/F11 are hard-coded in `CaptureFlow.setup_hotkeys` and F8 in `RecorderFlow.setup_hotkey`.

**How (our own choice; the developer may change details, not the criteria):**
- Both flows read `hotkeys.load(...)` from QSettings (`hotkeys/<action>`).
- On Windows they register through `hotkey_win.SystemHotkeys`; elsewhere through pynput with `hotkeys.to_pynput`; without global hotkeys (tests, `global_hotkeys=False`) through `QShortcut(QKeySequence(text))` as today.
- `CaptureFlow.apply_hotkeys(bindings) -> dict[str, str]` (and the same on `RecorderFlow` for `record`) re-registers and returns the failures; card 78's dialog calls it. A failed key keeps the old key working.
- The status bar line "Global hotkeys active: …" and the "Press F10 first" messages name the current keys.

## Acceptance criteria
- [ ] Given no saved keys, when the window starts, then F9/F10/Shift+F10/F11/F8 work as today (existing tests stay green).
- [ ] Given `hotkeys/region` saved as Ctrl+Shift+2, when the window starts, then the region shortcut is Ctrl+Shift+2 and F10 does nothing.
- [ ] Given `apply_hotkeys` with region on a key the fake system refuses, then it returns that failure, region still answers to the old key, and the other changes apply.
- [ ] Given a capture with no region yet, then the message names the current region key, not a hard-coded "F10".
- [ ] Given the recorder key changed to Ctrl+Shift+5, then Ctrl+Shift+5 starts and stops recording and the "Press … to stop" status names it.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/hotkeys.py
- src/snapdoc/hotkey_win.py (public functions only)
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/recorder_flow.py
- tests/test_capture_flow.py (the `fakes` fixture)

## Files to change
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/recorder_flow.py
- tests/test_capture_flow.py
- tests/test_recorder.py

## Tests to add
- `tests/test_capture_flow.py`: `test_default_keys_unchanged`, `test_saved_region_key_used`, `test_apply_keeps_old_key_on_clash`, `test_message_names_current_key`; `tests/test_recorder.py`: `test_record_key_from_settings`

## Ready-to-paste prompt
```
Do card 77 (docs/tasks/77-flows-use-saved-hotkeys.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/77-flows-use-saved-hotkeys.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: capture and record use the saved hotkeys (card 77)".
```
