# 61 · File size after export, warning over 20 MB

role: frontend
depends: 59, 60
size: S

**Story:** As a tester, I want to see how big my exported report is, and be offered a smaller one when it's too big to
email, so that I don't find out from a bounced email.
**Role:** frontend · **Size:** S · **Depends on:** 59, 60 · **Roadmap item:** — (bug: report file size)

**Why:** feedback after an action, without a pop-up on every export. The only interruption is when it matters (file too
big to email). See [REPORT_SIZE_REQUIREMENTS.md](../REPORT_SIZE_REQUIREMENTS.md) R5.

## Acceptance criteria
- [ ] Given an export succeeds, then the status bar shows `Exported <file name>, <size> (<quality label>)` for ~8 s, e.g. `Exported report.pdf, 2.4 MB (Standard)`; for Markdown and JSON it says `(original screenshots)`
- [ ] Given the exported file is over 20 MB and the choice isn't Standard, then a non-blocking notice (not a modal `QMessageBox`) says `This file is 23 MB, which may be too big to email.` with a `Re-export at Standard` button and a close button
- [ ] Given the user presses `Re-export at Standard`, then the setting changes to Standard (the settings panel shows it) and the same format is exported again to the same path
- [ ] Given the file is over 20 MB at Standard, then the notice says the size and suggests fewer steps or cropping, with no re-export button
- [ ] Given a cancelled or failed export, then no size message is shown
- [ ] Given the 20 MB limit, then it is one named constant with a comment (Outlook's default limit; Gmail is 25 MB)
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- docs/REPORT_SIZE_REQUIREMENTS.md (§3 R5)
- src/snapdoc/gui/export_flow.py (`run_export` only)
- src/snapdoc/gui/main_window.py (`export` and the status-bar setup only)

## Files to change
- src/snapdoc/gui/export_flow.py (size message and the over-limit notice)
- src/snapdoc/gui/main_window.py (wire only, if the notice needs a parent slot)
- tests/test_export_flow.py

## Steps
1. The size check after export is `Path(path).stat().st_size`; format it with the helper from card 60.
2. GUI tests: never open a modal dialog (CLAUDE.md gotcha); test the notice by finding its widget and clicking its button.

## Tests to add
- `tests/test_export_flow.py`: `test_status_shows_size_and_quality`, `test_markdown_says_original_screenshots`,
  `test_big_file_offers_reexport_at_standard`, `test_reexport_switches_to_standard`, `test_big_file_at_standard_has_no_button`,
  `test_cancelled_export_shows_nothing`

## Ready-to-paste prompt
```
Do card 61 (docs/tasks/61-export-size-feedback.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/61-export-size-feedback.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: show report size after export and offer a smaller one (card 61)".
```
