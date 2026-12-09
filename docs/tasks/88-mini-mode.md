# 88 · Mini mode: a slim floating capture bar

role: frontend
depends: —
size: M

**Story:** As a tester running a long test, I want to fold SnapDoc into a slim floating bar, so that I can capture, record and export without the big window covering the app under test.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G2 ("Mini mode") and §5 U9.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/mini_bar.py`: `MiniBar(QWidget)`, frameless, always on top, draggable by its grip: Region · Window · Full · Record (checked while recording) · "Steps 12" · Export · ⤢ (back to the full window). Buttons call the same handlers as the toolbar (pass `window._handlers()` or the actions). Entering mini mode hides the main window; leaving it shows it again. Position saved in QSettings `ui/mini_pos` and kept on screen. New ⋯ menu item and an `ActionSpec` "Mini mode" (recipe "Add a toolbar button"), icon `mini` in `icons.py`.

## Acceptance criteria
- [ ] Given the main window, when the tester picks Mini mode, then the main window hides and the mini bar shows at its saved position (or top-centre the first time).
- [ ] Given the mini bar, when Region is clicked, then the same region capture starts as from the toolbar, and the step count goes up by one after it.
- [ ] Given recording starts by F8, then the mini bar's Record button shows as checked.
- [ ] Given ⤢, then the mini bar hides and the main window shows on the current step.
- [ ] Given a saved position off every screen (a monitor was unplugged), then the bar opens on the primary screen.
- [ ] Given both themes, then the bar uses theme tokens (colour-guard green) and every button has a tooltip.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR`, `_handlers`, `_build_toolbar`)
- src/snapdoc/gui/icons.py (helpers and one existing icon)
- docs/ARCHITECTURE.md ("Add a toolbar button")

## Files to change
- src/snapdoc/gui/mini_bar.py (new)
- src/snapdoc/gui/main_window.py
- src/snapdoc/gui/icons.py (icon `mini`)
- tests/test_mini_bar.py (new)

## Tests to add
- `tests/test_mini_bar.py`: `test_enter_hides_main_window`, `test_region_button_captures`, `test_record_state_follows`, `test_restore_shows_main_window`, `test_offscreen_position_reset`, `test_tooltips_and_tokens`

## Ready-to-paste prompt
```
Do card 88 (docs/tasks/88-mini-mode.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/88-mini-mode.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: mini mode floating capture bar (card 88)".
```
