# 122 · A missing screenshot never deletes its caption and notes

role: backend
depends: —
size: M

**Story:** As a tester whose screenshot file is temporarily missing (a sync tool, a moved file), I want my caption and notes kept, so that opening and saving the session never destroys evidence.

**Why:** Bug B1, reproduced: `session.load` skips the step, and after two saves it is gone from `session.json` and the backup.

## Acceptance criteria
- [x] Given a session with a missing PNG, when it is opened and saved twice, then that step's entry (caption, result, notes, marks) is still in `session.json`.
- [x] Given the file is put back, when the session is reopened, then the step shows again in its old position.
- [x] Given a missing file, when the session opens, then the message says the step is hidden but kept (not "skipped").
- [x] Given no missing files, then `session.json` is the same as today.
- [x] Given the tester adds, deletes or reorders other steps, then the hidden entry is still kept.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/session.py (`load`, `save`, `to_dict`)
- src/snapdoc/document.py (`open`, `save`)
- src/snapdoc/gui/session_controller.py (`load`)
- tests/test_session.py

## Files to change
- src/snapdoc/session.py
- src/snapdoc/document.py
- src/snapdoc/gui/session_controller.py (the message only)
- tests/test_session.py

## Tests to add
- `test_missing_step_survives_two_saves`, `test_missing_step_returns_when_file_returns`, `test_hidden_entry_survives_edits`. `test_missing_image_is_skipped_and_reported` must still pass.

## Ready-to-paste prompt
```
Do card 122 (docs/tasks/122-missing-screenshot-keeps-step.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/122-missing-screenshot-keeps-step.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: keep the caption and notes of a missing screenshot (card 122)".
```
