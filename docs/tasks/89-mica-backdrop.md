# 89 · Mica backdrop on Windows 11

role: frontend
depends: —
size: S

**Story:** As a tester on Windows 11, I want SnapDoc's window to use the Mica backdrop like other Windows 11 apps, so that it looks current.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U7)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U7 **[Standard: Microsoft's Mica guidance; `DwmSetWindowAttribute` with `DWMWA_SYSTEMBACKDROP_TYPE`, Windows 11 build 22621+]**. ADR 0003 said "not now" to Mica; the owner put U7 in Round 10, so this card adds a one-line note to ADR 0003 that card 89 changes that point.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/backdrop.py`: `mica_supported(platform, build) -> bool` (pure; True on win32 with build >= 22621) and `apply_mica(window, dwm=None) -> bool` (sets `WA_TranslucentBackground` on the main window only, a per-widget transparent background for the window and toolbar area, and calls `DwmSetWindowAttribute(hwnd, 38, DWMSBT_MAINWINDOW=2)` through an injectable `dwm` object). On failure or older Windows it changes nothing (today's colours). Panels keep their surface colour so text contrast doesn't change. `app.py` calls it once after `MainWindow()` is created.

## Acceptance criteria
- [x] Given win32 build 22621, then `mica_supported` is True; given 22000 or Linux, then False.
- [x] Given a fake dwm that accepts the call, when `apply_mica` runs, then it calls attribute 38 with value 2 on the window's handle and returns True.
- [x] Given a fake dwm that returns an error, then `apply_mica` returns False and the window's attributes and style sheet are unchanged.
- [x] Given Linux (CI), then the app starts exactly as before (`--self-test` and the GUI tests green).
- [x] Given ADR 0003, then its "Not now" line notes that Mica is added by card 89.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/app.py (`main`)
- src/snapdoc/window_info.py (Windows-only pattern)
- docs/adr/0003-ui-design-system.md (the "Not now" line)

## Files to change
- src/snapdoc/gui/backdrop.py (new)
- src/snapdoc/gui/app.py
- tests/test_backdrop.py (new)
- docs/adr/0003-ui-design-system.md (one line)

## Tests to add
- `tests/test_backdrop.py`: `test_supported_builds`, `test_apply_calls_dwm`, `test_failure_changes_nothing`, `test_noop_off_windows`

## Ready-to-paste prompt
```
Do card 89 (docs/tasks/89-mica-backdrop.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/89-mica-backdrop.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Mica backdrop on Windows 11 (card 89)".
```
