# 78 · Shortcuts dialog: change keys, presets, clash warning

role: frontend
depends: 77
size: M

**Story:** As a tester, I want a short Shortcuts page where I press the new keys or pick a preset, so that I can move SnapDoc off the keys my app under test needs.
**Role:** frontend · **Size:** M · **Depends on:** 77 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G1 "Better" and "Done when".

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/shortcuts_dialog.py`: one row per `hotkeys.ACTIONS` entry (label + `QKeySequenceEdit` that records the next key press + "Reset"), a **Preset** drop-down (F-keys / Print Screen family / Ctrl+Shift+digits) and **Save** / **Cancel**. Under a row, a warning line (theme `warning`) shows `hotkeys.windows_warning` or a duplicate. On Save: `capture_flow.apply_hotkeys` + `recorder_flow.apply_hotkeys`; any failure is shown on its row ("Print Screen is used by another app — kept F9") and the dialog stays open. Opened from **⋯ › Shortcuts…** in `main_window.py`; the toolbar tooltips ("Region: … (F10)") show the current keys after Save.

## Acceptance criteria
- [ ] Given the dialog, when the tester picks the Print Screen preset and saves, then all five keys change, QSettings holds them, and the Region tooltip ends with "(Shift+Print)" (or the preset's key).
- [ ] Given the tester sets Window to F10 while Region has F10, then both rows show "Also used by …" and Save is disabled.
- [ ] Given Shift+F10 is chosen, then its row shows the context-menu warning but Save stays enabled (a warning, not an error).
- [ ] Given the fake system refuses one key on Save, then that row names the key and says the old key stays; the others are saved.
- [ ] Given F11 reassigned to Ctrl+Shift+3 (fake global hotkeys), when F11 is sent, then no capture starts.
- [ ] Given Cancel, then nothing changes.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/hotkeys.py
- src/snapdoc/gui/capture_flow.py (`apply_hotkeys` only)
- src/snapdoc/gui/recorder_flow.py (`apply_hotkeys` only)
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR`, `_build_settings_menu_item`)
- docs/ARCHITECTURE.md ("Add a toolbar button")

## Files to change
- src/snapdoc/gui/shortcuts_dialog.py (new)
- src/snapdoc/gui/main_window.py (menu item, tooltips)
- tests/test_shortcuts_dialog.py (new)
- tests/test_gui.py (menu item)

## Tests to add
- `tests/test_shortcuts_dialog.py`: `test_preset_saves_all`, `test_duplicate_blocks_save`, `test_windows_warning_shown`, `test_refused_key_kept`, `test_old_key_released`, `test_cancel_changes_nothing`; `tests/test_gui.py`: `test_more_menu_has_shortcuts`

## Ready-to-paste prompt
```
Do card 78 (docs/tasks/78-shortcuts-dialog.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/78-shortcuts-dialog.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Shortcuts dialog with presets (card 78)".
```
