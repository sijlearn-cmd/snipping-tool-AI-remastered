# 43 · Command bar: groups, labels beside icons, More menu, capture options

**Why:** The main toolbar has 24 items (~1,900 px), so at 1280 px wide Export, New, Open and Theme fall into
Qt's hidden "»" menu. Competitors show far fewer top-level commands and keep rare ones one click away (UI_SPEC §2-3).

**Status:** todo  ·  **Role:** frontend  ·  **Size:** M  ·  **Depends on:** 40, 41, 42  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want a short, grouped toolbar with the capture commands first, so that I find
what I need without scanning two dozen buttons.

Design: [UI_SPEC §4](../UI_SPEC.md#4-spec-a-command-bar-main-toolbar) and [ADR 0003](../adr/0003-ui-design-system.md); picture: [mockup](../design/ui-revamp-light.png) (top bar).

## Acceptance criteria
- [ ] Given the main window resized to 1024 px wide, when shown, then no toolbar action is hidden (the toolbar's extension button `qt_toolbar_ext_button` is not visible)
- [ ] Given the toolbar, then from the left it reads: Region, Full screen, Window, Repeat, Record, capture options │ Import, then a spacer, then the export buttons and ⋯ at the right edge; text sits beside 20 px icons; only ⋯ is icon-only
- [ ] Given ⋯ is clicked, then a menu shows New session, Open session…, ─, Theme ▸ with Light / Dark / System as radio items (the current one checked); picking one applies it at once, re-tints the icons and is remembered in QSettings `theme`
- [ ] Given the capture-options button, then its text is "No delay" or "Delay N s"; its menu holds the delay spin box (0-10 s) and the screen list (All screens, Screen 1…, default as today); a capture uses the chosen values
- [ ] Given the toolbar, then it has no Up, Down, Delete, Duplicate, Replace, Auto-fit, Watermark or Theme button; the watermark switch in the settings panel still turns the preview watermark on and off
- [ ] Given Record is turned on (click or F8), then the button is checked, reads "Recording" and has the `danger_subtle` look (property `recording="true"`); off, it reads "Record"
- [ ] Given every toolbar button, then its tooltip reads "Name: what it does (Key)" where a key exists, its focus policy is `Qt.TabFocus`, and no two buttons share an icon
- [ ] Given F8, F9, F10, Shift+F10, F11, then they work as before
- [ ] Given `build_toolbar` called without an icon colour, then icons use `theme.current_tokens()["text"]`, not `#888888`
- [ ] Given the tests that used `actions["theme"]`, `["watermark"]`, `["duplicate"]`, `["auto_fit"]`, `["replace_image"]`, then they now drive the new places (⋯ menu, settings panel, step-list header from card 42) and pass
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/adr/0003-ui-design-system.md, docs/UI_SPEC.md (§4 only)
- docs/ARCHITECTURE.md (recipe "Add a toolbar button" only)
- src/snapdoc/gui/actions.py
- src/snapdoc/gui/main_window.py
- src/snapdoc/gui/capture_flow.py (`__init__` only: how it reads delay and screen)
- src/snapdoc/gui/theme.py (`THEMES`, `saved_theme`, `cycle_theme`, `current_tokens` only)
- tests/test_gui.py (tests that use the actions named above only; find them with `grep -n 'actions\["' tests/test_gui.py`)

## Files to change
- src/snapdoc/gui/actions.py (`ActionSpec` gains `group`, `align_right`, `text_beside`, `menu`; `build_toolbar` adds group separators, the spacer and menu buttons)
- src/snapdoc/gui/main_window.py (new `MAIN_TOOLBAR`, handlers, capture-options and ⋯ menus; wiring only)
- tests/test_actions.py (new)
- tests/test_gui.py (move the tests of removed buttons)

## Steps
1. Keep the toolbar as data: menus are lists of action ids in `ActionSpec.menu`; handlers stay in `_handlers()`.
   A separator goes in automatically where `group` changes (replaces `separator_before`).
2. Capture options: put the existing `self.delay` and `self.monitor` widgets into a `QWidgetAction` inside the menu,
   so `capture_flow.py` doesn't change. Update the button text when the delay changes.
3. Theme radio items: one `QActionGroup`, built from `theme.THEMES`; reuse `theme` helpers, don't duplicate them.
4. The five export buttons stay for now (card 44 turns them into one split button); put them right-aligned before ⋯.
5. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_actions.py`: `test_group_change_adds_separator`, `test_align_right_adds_spacer`, `test_menu_spec_builds_menu_button`,
  `test_text_beside_icon`, `test_missing_handler_raises` (kept behaviour).
- `tests/test_gui.py`: `test_toolbar_fits_1024_px`, `test_more_menu_theme_items`, `test_capture_options_label_and_values`,
  `test_record_button_shows_recording_state`, `test_removed_buttons_are_gone`, plus the moved tests.

## Ready-to-paste prompt
```
Do card 43 (docs/tasks/43-command-bar.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/43-command-bar.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: grouped command bar with More and capture-options menus (card 43)".
```
