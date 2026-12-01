# 17 · Capture the active window

**Why:** Clean evidence of just the app under test, without the taskbar or other windows.

**Size:** S  ·  **Depends on:** card 04

## Files to read
- CLAUDE.md
- core/capture.py
- gui/main_window.py — `_build_toolbar`, `start_capture`, `_do_capture`, `_setup_hotkeys`

## Files to change
- core/capture.py (`active_window_rect()` + `grab_rect`)
- core/window_info.py (new: per-OS active window title + rect)
- gui/main_window.py (Window button, F11 hotkey)
- tests/test_window_info.py (new)

## Steps
1. window_info.py: Windows via ctypes (GetForegroundWindow, GetWindowRect, GetWindowTextW); macOS/Linux: try `pywinctl` if installed, else return None (fallback to full screen with a status message).
2. During capture SnapDoc hides itself, so the active window is the app under test; capture after the delay.
3. Toolbar button 'Window (F11)' and global hotkey F11.

## Acceptance criteria
- [ ] On Windows, F11 captures only the foreground window
- [ ] Where unsupported, it falls back to full screen and says so
- [ ] No crash when no window is active
- [ ] `pytest -q` passes

## Tests to add
- Unit test the fallback path (monkeypatch platform) and rect clamping to screen bounds.

## Ready-to-paste prompt
```
Work on docs/tasks/17-active-window-capture.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 17: Capture the active window".
```
