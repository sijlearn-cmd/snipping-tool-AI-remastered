# 51 · Settings panel: one always-visible collapse/expand button

role: frontend
depends: —
size: S

**Story:** As a tester, I want one button that hides and shows the report settings, and that I can always
see, so that I get more room for the screenshot and never lose the settings.
**Role:** frontend · **Size:** S · **Depends on:** — · **Type:** bug · **Roadmap item:** — (bug: settings can't be reopened)

**Why:** When collapsed, the strip is 40 px wide but the group box padding uses all of it, so the reopen button is
**0 px wide** (measured `QRect(22, 380, 0, 27)`). The state is saved, so a restart doesn't help. The splitter can
also drag the panel to 0 px. Full requirement: [UI_FIX_REQUIREMENTS.md R2](../UI_FIX_REQUIREMENTS.md#r2-the-settings-panel-can-always-be-brought-back);
picture: [today](../design/round7-evidence/today-dark-settings-collapsed.png). Owner's decisions: a button,
**no keyboard shortcut**; keep a ⋯ More menu item as a backup.

## Acceptance criteria
- [ ] Given the panel is open, then "Report settings" (role `body_strong`) and the button share **one header row**, button at the right end: icon ›, tooltip and accessible name "Hide report settings", 32 × 32 px
- [ ] Given the panel is open, when the button is clicked, then the panel shrinks to a strip and the **same button stays fully visible at the top of the strip**: icon ‹, tooltip and accessible name "Show report settings", width and height ≥ 24 px (32 × 32 preferred)
- [ ] Given the panel is collapsed, when the button is clicked, then the panel opens again
- [ ] Given the panel is collapsed and SnapDoc restarts (a new `SettingsPanel` with the same QSettings), then the strip and its button are visible and ≥ 24 px wide
- [ ] Given the ⋯ More menu, then it has a checkable "Report settings" item (checked = panel open) that toggles the panel and stays in step when the button is used
- [ ] Given the splitter, when the settings panel or the step list is dragged to the edge, then it can't reach 0 px (`setCollapsible(index, False)` for both side panes)
- [ ] Given keyboard only, when the user tabs to the button and presses Space, then the panel toggles
- [ ] No keyboard shortcut is added for this toggle
- [ ] Existing `test_settings_panel_collapses_and_remembers` (tests/test_gui.py) still passes; keep the attribute name `chevron`
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R2 only)
- src/snapdoc/gui/settings_panel.py (lines 1-75: `set_collapsed`, `_build` start)
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` "more" entry, `_build_theme_menu`, `_build_body`)
- src/snapdoc/gui/icons.py (outline only: is there a chevron glyph? else keep `setArrowType`)
- tests/test_gui.py (`window` fixture, `test_more_menu_theme_items`, `test_settings_panel_collapses_and_remembers` only)

## Files to change
- src/snapdoc/gui/settings_panel.py (header row; strip wide enough for the button: give the strip its own small margins, or raise `STRIP_WIDTH`)
- src/snapdoc/gui/main_window.py (More-menu item; splitter `setCollapsible`)
- tests/test_settings_panel.py
- tests/test_gui.py (More-menu item and splitter tests only)

## Steps
1. Measure first: write the test that fails today (collapsed button width ≥ 24 px), then fix.
2. The strip's width must fit the button plus the group box border and padding; when collapsed, make the
   padding and margins small in this file (layout `setContentsMargins`, or a widget style sheet with padding only,
   no colours) rather than guessing a bigger strip. Don't edit `theme.py`: card 54 owns it.
3. Keep the panel's public API (`set_collapsed`, `is_collapsed`, `chevron`) so other code and tests keep working.
4. Don't regroup the fields into boxes: that is card 56.
5. Docs: put the User Guide line you'd add in your changes note (the manager folds docs).

## Tests to add
- `tests/test_settings_panel.py`: `test_header_row_has_title_and_button`, `test_collapsed_button_is_visible_and_clickable`
  (width/height ≥ 24 after `show()`), `test_collapsed_state_after_restart_shows_button`, `test_button_tooltips_follow_state`,
  `test_button_works_by_keyboard`.
- `tests/test_gui.py`: `test_more_menu_toggles_report_settings`, `test_splitter_side_panes_not_collapsible`.

## Ready-to-paste prompt
```
Do card 51 (docs/tasks/51-settings-toggle-button.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/51-settings-toggle-button.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: settings panel always has a visible collapse/expand button (card 51)".
```
