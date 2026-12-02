# 16 · Step status, expected/actual and test case ID: data and editor

**Why:** Turns a picture book into real test evidence (first half of the "Step status and notes" roadmap item).

**Status:** done  ·  **Size:** M  ·  **Depends on:** —  ·  **Roadmap item:** Step status and notes

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md — recipe "Add a per-step field"
- src/snapdoc/model.py — `Step`
- src/snapdoc/gui/step_editor.py
- src/snapdoc/document.py

## Files to change
- src/snapdoc/document.py (`set_status`, `set_note(step_id, key, text)` storing in `Step.extra`)
- src/snapdoc/gui/step_editor.py (Pass / Fail / Blocked toggle; optional Expected and Actual fields)
- src/snapdoc/gui/step_list.py (coloured dot per status)
- src/snapdoc/model.py + src/snapdoc/gui/settings_panel.py (`test_case_id` report setting, recipe "Add a report setting")
- src/snapdoc/gui/main_window.py (connect the editor's new `statusChanged` / `noteEdited` signals to `Document`; added during the session, the card missed it)

## Steps
1. Use `Step.extra` (`status`, `expected`, `actual`) so `session.json` needs no format change.
2. Add `test_case_id: str = ""` to `ReportSettings` with one row in SettingsPanel; card 17 prints it.
3. Shortcuts: Ctrl+Shift+P / Ctrl+Shift+F for pass/fail on the current step.

## Acceptance criteria
- [x] Status, expected and actual are saved and reload
- [x] Old sessions load with no status
- [x] The list shows a status dot
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_document.py`: setters; `tests/test_session.py`: round trip of `extra`; `tests/test_gui.py`: buttons, shortcut, notes and test case ID autosave.

## Ready-to-paste prompt
```
Work on docs/tasks/16-step-status-editor.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
