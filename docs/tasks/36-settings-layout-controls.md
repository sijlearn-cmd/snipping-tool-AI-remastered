# 36 · Settings panel: logo, cover page, contents, screenshots per page

**Why:** The owner tests as a customer; without controls in the app the new layout options are invisible.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 28  ·  **Roadmap item:** Report templates

**Story:** As a tester, I want checkboxes and a logo picker in the report settings, so that I can
choose the report layout without editing JSON files.

## Acceptance criteria
- [x] Given the settings panel, when it opens, then it shows "Cover page", "Table of contents", "Screenshots per page" (1 or 2) and "Logo" (Choose… / Clear) under the Template row
- [x] Given I tick "Cover page" and pick "2" per page, when settings are read, then `ReportSettings.cover_page` is True and `steps_per_page` is 2, and the session autosaves them
- [x] Given I choose a PNG or JPEG logo, when I confirm, then `logo_path` is set and the file name is shown; "Clear" empties it
- [x] Given I choose a file that is not a readable image (`common.logo_file` returns None), when I confirm, then `logo_path` is not set and a short inline warning label appears (no modal dialog)
- [x] Given a session with these fields set, when it is opened, then the controls show the saved values (`set_settings`)
- [x] ruff, ruff format, mypy, pytest pass; `settings_panel.py` stays under 300 lines

## Files to read
- CLAUDE.md, docs/adr/0001-report-layout-and-logo.md
- src/snapdoc/gui/settings_panel.py (`_build`, `_read`, `set_settings`)
- src/snapdoc/export/common.py (`logo_file` from card 28)
- tests/test_gui.py (how settings panel tests are written; outline with grep first)

## Files to change
- src/snapdoc/gui/settings_panel.py
- tests/test_settings_panel.py (new; `tests/test_gui.py` is already 531 lines)
- docs/USER_GUIDE.md (short "Report layout and logo" section, incl. `"logo"` in a JSON template)

## Steps
1. Follow the "Add a report setting" recipe in ARCHITECTURE.md: one row in `_build`, one line each in `_read` and `set_settings`.
2. The file dialog is `QFileDialog.getOpenFileName` with filter "Images (*.png *.jpg *.jpeg)"; tests monkeypatch it.
3. Do not remember the logo across sessions in QSettings (card 25's keys); a team logo belongs in a template.

## Tests to add
- `tests/test_settings_panel.py`: `test_layout_controls_write_settings`, `test_logo_choose_and_clear` (monkeypatched dialog),
  `test_bad_logo_shows_warning_not_set`, `test_set_settings_shows_layout_values`.

## Ready-to-paste prompt
```
Do card 36 (docs/tasks/36-settings-layout-controls.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/36-settings-layout-controls.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: report layout controls in settings (card 36)".
```
