# 134 · Export warns when steps with a missing screenshot are left out

role: frontend
depends: 122
size: S

**Story:** As a tester, I want to be told before an export leaves steps out, so that I never hand over an incomplete report without knowing.

**Why:** Reported while doing card 122. Steps whose screenshot file is missing are kept in the session but not exported, and only the open-session message says so.

## Acceptance criteria
- [x] Given hidden steps, when the tester exports, then a message says how many steps will be left out and offers Export anyway or Cancel.
- [x] Given Cancel, then no file is written.
- [x] Given no hidden steps, then no new message appears.
- [x] Each new test was seen to fail before the change (say so in the PR).
  (The no-warning test guards existing behaviour, so it was seen to fail against an always-warn version of the change.)
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/export_flow.py (`run_export`)
- src/snapdoc/document.py (`hidden`)
- tests/test_export_flow.py

## Files to change
- src/snapdoc/gui/export_flow.py
- tests/test_export_flow.py

## Tests to add
- `test_export_warns_about_hidden_steps`, `test_export_cancelled_writes_nothing`, `test_no_warning_without_hidden_steps`.

## Ready-to-paste prompt
```
Do card 134 (docs/tasks/134-export-warns-missing-screenshots.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/134-export-warns-missing-screenshots.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: export warns before leaving out steps (card 134)".
```
