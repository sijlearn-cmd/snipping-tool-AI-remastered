# 12 · Capture the active window

**Why:** Clean evidence of only the app under test, without the taskbar or other windows.

**Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Active-window capture

## Files to read
- CLAUDE.md
- src/snapdoc/capture.py — `grab`
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/main_window.py — `MAIN_TOOLBAR`

## Files to change
- src/snapdoc/window_info.py (new, no Qt: active window title + rectangle per OS)
- src/snapdoc/capture.py (`grab_rect(rect)`)
- src/snapdoc/gui/capture_flow.py (mode "window", F11 hotkey)
- src/snapdoc/gui/main_window.py (Window button)

## Steps
1. Windows: ctypes `GetForegroundWindow`, `DwmGetWindowAttribute(DWMWA_EXTENDED_FRAME_BOUNDS)` (avoids the invisible border), `GetWindowTextW`. Other OSes: return None → fall back to full screen with a status message.
2. The window info is read after SnapDoc hides itself, so the active window is the app under test.
3. Rectangle is in physical pixels; clamp to the virtual screen.
4. `gui/main_window.py` is near the 300-line limit: put new handler logic in a small `gui/*_flow.py` module (like `export_flow.py`) and keep only the `ActionSpec` + one-line mapping in main_window.

## Acceptance criteria
- [ ] On Windows, F11 captures only the front window *(code done; owner to check on Windows)*
- [x] Elsewhere it falls back to full screen and says so
- [x] No crash when no window is active
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_capture.py`: `grab_rect` clamping; `window_info` fallback (monkeypatch `sys.platform`).

## Ready-to-paste prompt
```
Work on docs/tasks/12-active-window-capture.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
