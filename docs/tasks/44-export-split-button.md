# 44 · Export split button that remembers the last format

**Why:** Five separate export buttons take a fifth of the toolbar, yet most testers use one format every
day. Snagit has one Share button; Fluent says one accent (primary) button per view (UI_SPEC §4).

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 43  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want one Export button that uses my usual format, with the others one click
away, so that exporting is a single click.

Design: [UI_SPEC §4](../UI_SPEC.md#4-spec-a-command-bar-main-toolbar) (Export row); picture: [mockup](../design/ui-revamp-light.png) (top right).

## Acceptance criteria
- [x] Given a first run, then the right side shows one split button "Export Word" with the `export` icon and the accent fill (property `accent="true"`), and no separate Word/PDF/HTML/Markdown/JSON buttons
- [x] Given its main part is clicked, then it exports in the last used format (first run: Word), through the existing `run_export`
- [x] Given its ▾ part is clicked, then a menu lists Word, PDF, HTML, Markdown and JSON with their icons; choosing one exports in that format
- [x] Given an export in PDF that writes a file, then the button reads "Export PDF" and QSettings `export/last_format` is `"pdf"`; after a restart it still reads "Export PDF"
- [x] Given the save dialog is cancelled or there are no steps, then the remembered format does not change
- [x] Given `export/last_format` holds an unknown value, then the button falls back to Word
- [x] Given the whole window, then exactly one widget has `accent="true"`
- [x] Given the existing export tests in `tests/test_gui.py`, then they pass (update only how they find the export action)
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§4 only)
- src/snapdoc/gui/export_flow.py
- src/snapdoc/gui/actions.py (`ActionSpec`, `build_toolbar` only)
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR`, `_handlers`, `export` only)

## Files to change
- src/snapdoc/gui/export_flow.py (`FORMAT_LABELS`, `last_format(qs)`, `remember_format(qs, kind)`)
- src/snapdoc/gui/actions.py (a split-button kind: `QToolButton` with `MenuButtonPopup`, if card 43 didn't add one)
- src/snapdoc/gui/main_window.py (one export spec instead of five; wiring only)
- tests/test_export_flow.py (new)

## Steps
1. `last_format` / `remember_format` are small QSettings helpers in `export_flow.py`, next to `run_export`.
2. Remember the format only when `run_export` returns a path.
3. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_export_flow.py`: `test_last_format_defaults_to_word`, `test_unknown_saved_format_falls_back`,
  `test_main_click_uses_last_format`, `test_menu_choice_exports_and_is_remembered` (monkeypatch the save dialog and
  `QDesktopServices.openUrl` like the existing export test), `test_cancel_keeps_format`, `test_only_one_accent_button`.

## Ready-to-paste prompt
```
Do card 44 (docs/tasks/44-export-split-button.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/44-export-split-button.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Export split button remembers the last format (card 44)".
```
