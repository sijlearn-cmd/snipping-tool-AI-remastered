# 81 · Export opens the Export dialog

role: frontend
depends: 80
size: S

**Story:** As a tester, I want pressing Export to show the Export dialog first, so that I can check the options before the file is written.
**Role:** frontend · **Size:** S · **Depends on:** 80 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U2. Card 80 built the dialog; this card puts it in the export path.

**How (our own choice; the developer may change details, not the criteria):**
`export_flow.run_export` shows `ExportDialog` before the save dialog (skipped when `path` is given, i.e. the "re-export at Standard" button). On OK it copies the edited fields into `doc.settings` (the object the side panel edits today; there is no `Document` setter for settings) and calls an `on_settings_changed` callback that `MainWindow.export` passes (refresh the panel with `settings_panel.set_settings(doc.settings)`, then `_on_settings_changed()`; not
`_show_document`, which cancels the pending autosave), so the side panel and watermark stay in sync until card 82 removes the panel. The chosen format is remembered with `remember_format`.

## Acceptance criteria
- [x] Given 2 steps, when the tester clicks Export, then the Export dialog opens with the last format selected; OK then shows the save dialog.
- [x] Given the tester ticks Watermark in the dialog and exports, then the file has the watermark and the side panel's Watermark box is ticked too.
- [x] Given Cancel in the Export dialog, then no save dialog opens and nothing changes.
- [x] Given the "re-export at Standard" button after a big export, then no Export dialog opens (the path is known).
- [x] Given no steps, then the "Capture at least one screenshot first" message shows and no dialog opens.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/export_flow.py
- src/snapdoc/gui/export_dialog.py (public API only)
- src/snapdoc/gui/main_window.py (`export`, `_reexport_at_standard`, `_on_settings_changed`)
- tests/test_export_flow.py

## Files to change
- src/snapdoc/gui/export_flow.py
- src/snapdoc/gui/main_window.py (`export` passes the callback)
- tests/test_export_flow.py

## Tests to add
- `tests/test_export_flow.py`: `test_export_shows_dialog_first`, `test_dialog_changes_sync_panel`, `test_cancel_dialog_no_save`, `test_reexport_skips_dialog`, `test_no_steps_no_dialog` (QMessageBox monkeypatched)

## Ready-to-paste prompt
```
Do card 81 (docs/tasks/81-export-opens-dialog.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/81-export-opens-dialog.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Export opens the Export dialog (card 81)".
```
