# 76 · Windows system hotkeys module

role: backend
depends: 74, 75
size: M

**Story:** As a tester on Windows, I want SnapDoc's capture keys to be held by Windows for SnapDoc, so that the app under test never sees them and I'm told when another app already owns a key.
**Role:** backend · **Size:** M · **Depends on:** 74, 75 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G1 "Done when". Follows ADR 0005 (card 75): if the ADR picked another option, change this card to match before starting.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/hotkey_win.py` (no Qt), like `window_info.py` (Windows only, a safe no-op elsewhere):
- `class SystemHotkeys`: `register(bindings: dict[str, Hotkey], on_press: Callable[[str], None]) -> dict[str, str]` returns the actions that failed with a plain reason ("Print Screen is used by another app"); `unregister_all()`.
- `supported(platform=None) -> bool` (True only on win32).
- Win32 calls (`RegisterHotKey`, `UnregisterHotKey`, `GetMessageW`, `PostThreadMessageW`) go through one small injectable `user32` object, so tests pass a fake that records calls and can return "already registered" (1409).
- `to_win(hotkey) -> tuple[int, int]` (MOD_* flags with `MOD_NOREPEAT`, virtual-key code) is pure and tested on every platform.

## Acceptance criteria
- [x] Given F10 and Shift+F10, when `to_win` runs, then they give VK_F10 with no modifier and with MOD_SHIFT, both with MOD_NOREPEAT.
- [x] Given a fake user32 that accepts every key, when `register` runs for the F-key preset, then 5 keys are registered and the result is empty.
- [x] Given a fake user32 that refuses Print with error 1409, then the result maps that action to "Print Screen is used by another app" and the other keys are still registered.
- [x] Given a registered set, when the fake posts `WM_HOTKEY` for the region id, then `on_press("region")` is called once.
- [x] Given `unregister_all()`, then every id is unregistered and the message thread ends (joined in the test with a timeout).
- [x] Given Linux or macOS, then `supported()` is False and `register` returns every action as "not supported here" without calling user32.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/adr/0005-system-hotkeys.md
- src/snapdoc/hotkeys.py
- src/snapdoc/window_info.py (for the Windows-only pattern)

## Files to change
- src/snapdoc/hotkey_win.py (new)
- tests/test_hotkey_win.py (new)

## Tests to add
- `tests/test_hotkey_win.py`: `test_to_win_codes`, `test_register_all`, `test_taken_key_reported`, `test_wm_hotkey_calls_back`, `test_unregister_stops_thread`, `test_not_supported_elsewhere`

## Ready-to-paste prompt
```
Do card 76 (docs/tasks/76-windows-system-hotkeys.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/76-windows-system-hotkeys.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Windows system hotkeys (card 76)".
```
