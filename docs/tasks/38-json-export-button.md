# 38 · Export JSON button and save dialog

**Why:** Card 37 adds the exporter; testers also need to make a JSON report from the app,
not only from code.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 37  ·  **Roadmap item:** Export to HTML and JSON

**Story:** As a tester, I want an "Export JSON" button next to Word, PDF, HTML and Markdown,
so that I can hand my run to a script or a test-management tool in one click.

## Acceptance criteria
- [ ] Given the main window, when it opens, then the toolbar shows a "JSON" button after "Markdown" with its own icon (curly braces) and the tooltip "Export .json plus images folder"
- [ ] Given a session with steps, when the user clicks JSON, then the save dialog suggests `<title>.json` with the filter "JSON data (*.json)", and the saved file is the card 37 export
- [ ] Given the user types a name without `.json`, when they save, then `.json` is added
- [ ] Given no steps, when the user clicks JSON, then they see "Capture at least one screenshot first." and nothing is written (existing `run_export` behaviour; check it covers json)
- [ ] Given the export folder can't be written, when the user saves, then they get the existing friendly warning (no crash, no modal left open in tests)
- [ ] Given the User Guide, when a tester reads "Export", then it lists all five formats and says the JSON is for tools and comes with an images/ folder (and drops the stale "coming soon" line)
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` and the action→handler map near `export_md` only)
- src/snapdoc/gui/export_flow.py (`FORMATS`, `run_export`)
- src/snapdoc/gui/icons.py (`_html`, `_markdown` and the icon table only)
- tests/test_gui.py (`test_every_toolbar_button_has_an_icon` and the export test near line 150 only)
- docs/USER_GUIDE.md ("Export" section only)

## Files to change
- src/snapdoc/gui/export_flow.py (`FORMATS["json"] = (".json", "JSON data (*.json)")`)
- src/snapdoc/gui/main_window.py (`ActionSpec("export_json", "JSON", ..., icon="json")` + handler `self.export("json")`)
- src/snapdoc/gui/icons.py (`_json`: a pair of curly braces, drawn like `_html`)
- docs/USER_GUIDE.md ("Export" section)
- tests/test_gui.py (two tests below)

## Steps
1. One `FORMATS` entry (CLAUDE.md gotcha: every export format needs one).
2. One `ActionSpec` after `export_md` and one line in the handler map; no logic in `main_window.py`.
3. Icon drawn with `QPainter` like the others (tinted from the theme, no image file).
4. User Guide: one short paragraph per format is enough; say JSON is meant for tools and scripts.

## Tests to add
- `tests/test_gui.py`: `test_json_format_registered` (FORMATS entry + toolbar action exist; the existing
  icon test then covers the icon), `test_export_json_writes_file` (monkeypatch `QFileDialog.getSaveFileName`
  and `QDesktopServices.openUrl` like the existing export test; the .json and images/ appear).

## Ready-to-paste prompt
```
Do card 38 (docs/tasks/38-json-export-button.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/38-json-export-button.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Export JSON button (card 38)".
```
