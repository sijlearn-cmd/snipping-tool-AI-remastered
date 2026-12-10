# 82 · Header strip replaces the settings panel

role: frontend
depends: 79, 81
size: M

**Story:** As a tester, I want only Test case ID, Tester and Environment in a thin strip above the screenshot, so that the canvas gets the width the settings panel used to take.
**Role:** frontend · **Size:** M · **Depends on:** 79, 81 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U2, U3)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U2 (the form takes a quarter of the width) and U3 (folding it leaves a blank 250 px strip). With the panel gone, U3 is solved too, so it gets no card of its own.

**How (our own choice; the developer may change details, not the criteria):**
- New `src/snapdoc/gui/report_header.py`: `ReportHeader` = `ReportForm(sections={"header"})` laid out in one row (Test case ID, Tester, Environment; Title stays in the Export dialog), with `set_settings` / `changed`.
- `main_window.py`: the splitter has two panes (steps, editor); the header strip sits above them; **⋯ › Report settings** becomes "Report settings…" and opens the Export dialog's options without exporting (OK saves, Cancel doesn't). `_show_document` fills the strip.
- `quality_menu.py` takes two callables (`get_quality`, `set_quality`) instead of a `SettingsPanel`.
- Delete `gui/settings_panel.py` and `tests/test_settings_panel.py`; move any test still worth keeping to `tests/test_report_form.py`. Update CLAUDE.md's file-map row ("settings form").

## Acceptance criteria
- [x] Given the main window at 1280 px wide, then there are two panes and the editor is at least 250 px wider than before (measure `editor.width()`).
- [x] Given the tester types a Tester name in the strip, then the session saves it and the next export uses it.
- [x] Given **⋯ › Report settings…**, when the tester ticks Cover page and presses OK, then the setting is saved and no file is exported.
- [x] Given the Export menu's image quality item, when Small is picked, then `doc.settings.image_quality` is `small` (no panel involved).
- [x] Given an old session with every setting filled, when opened, then the strip shows its three fields and the Export dialog shows the rest.
- [x] Given `settings_panel.py` deleted, then nothing imports it (`tests/test_architecture.py` and the full suite pass).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/main_window.py (`_build_body`, `_build_settings_menu_item`, `_show_document`, `_on_settings_changed`)
- src/snapdoc/gui/report_form.py
- src/snapdoc/gui/quality_menu.py
- src/snapdoc/gui/export_dialog.py (public API only)

## Files to change
- src/snapdoc/gui/report_header.py (new)
- src/snapdoc/gui/main_window.py
- src/snapdoc/gui/quality_menu.py
- src/snapdoc/gui/settings_panel.py (deleted) with tests/test_settings_panel.py (deleted)
- tests: tests/test_report_header.py (new), tests/test_gui.py, tests/test_quality_menu.py; CLAUDE.md (one row)

## Tests to add
- `tests/test_report_header.py`: `test_three_fields_only`, `test_edit_saves`; `tests/test_gui.py`: `test_two_panes_wider_editor`, `test_report_settings_item_opens_options`, `test_old_session_fills_strip`; `tests/test_quality_menu.py`: `test_sets_quality_on_document`

## Ready-to-paste prompt
```
Do card 82 (docs/tasks/82-header-strip.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/82-header-strip.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: header strip replaces the settings panel (card 82)".
```
