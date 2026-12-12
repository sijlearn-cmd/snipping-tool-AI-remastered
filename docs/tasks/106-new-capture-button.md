# 106 · One "New capture" button with a mode menu

role: frontend
depends: —
size: M

**Story:** As a tester, I want one clear **New capture** button with the capture modes in its menu, so that the first thing to do is obvious and no toolbar label is cut off.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Round 12: makeover (R1)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) T1, T2. Today six capture items share the bar, and at 1280 px the labels show as "R…n", "Full…reen", "No …lay" (render in `docs/design/round12-evidence/`). Fewer top-level commands, rare ones one click away **[Best practice: NN/g progressive disclosure]**.

**How (our own choice; the developer may change details, not the criteria):**
- `MAIN_TOOLBAR` becomes: **New capture** (a split button), **Record clicks**, **Import** | right side: **Export report** (split, accent, as today), **More**.
- The New capture button's main click repeats the last mode used (QSettings `capture/last_mode`, default `region`); its label is "New capture" and its tooltip names that mode and its key, e.g. "New capture: Region (F10)".
- Its menu lists, in order: Region, Window, Full screen, Repeat last region, `-`, the delay widget, the screen widget. These keep their existing action ids (`capture_region`, `capture_window`, `capture_full`, `capture_repeat`) and handlers, so hotkeys, the mini bar and `KEY_TIPS` keep working.
- `record` keeps its id; its text becomes "Record clicks". Export's text becomes "Export report" (the last format stays in the tooltip and menu).
- Picking a mode in the menu starts that capture and remembers it as the last mode.

## Acceptance criteria
- [x] Given a 1280 px wide window, then every toolbar label is shown in full (no "…", no icon-only fallback).
- [x] Given a 1024 px wide window, then nothing is pushed into Qt's "»" overflow menu.
- [x] Given the tester picks **Window** from the New capture menu, when they later click the New capture button itself, then a window capture starts.
- [x] Given a fresh QSettings, when the tester clicks New capture, then a region capture starts.
- [x] Given the tester presses F10 / F9 / F11 / Shift+F10, then the same captures start as today (hotkeys unchanged).
- [x] Given the mini bar is open, then its buttons still work (it uses the same action ids).
- [x] Error case: given QSettings holds an unknown `capture/last_mode`, then New capture falls back to Region.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md ("Add a toolbar button" recipe only)
- src/snapdoc/gui/main_window.py (`KEY_TIPS`, `MAIN_TOOLBAR`, `_handlers`, the toolbar build, `delay`/`monitor` only)
- src/snapdoc/gui/actions.py (`ActionSpec`, `_menu_for`, `build_toolbar`)
- tests/test_gui.py and tests/test_actions.py (only the tests that name toolbar ids or order)

## Files to change
- src/snapdoc/gui/main_window.py
- tests/test_gui.py (update the toolbar order test; add the new ones)
- tests/test_actions.py (only where it lists capture ids)
- tests/test_icons.py (only if a test names a removed toolbar item)

## Tests to add
- `tests/test_gui.py`: `test_toolbar_labels_fit_at_1280`, `test_no_overflow_at_1024`, `test_new_capture_repeats_last_mode`, `test_new_capture_defaults_to_region`, `test_unknown_last_mode_falls_back_to_region`, `test_mode_menu_order`.

## Ready-to-paste prompt
```
Do card 106 (docs/tasks/106-new-capture-button.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/106-new-capture-button.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: one New capture button with a mode menu (card 106)".
```
