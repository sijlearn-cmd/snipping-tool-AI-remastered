# 125 · A screenshot deleted while SnapDoc is open doesn't raise errors

role: frontend
depends: 122
size: S

**Story:** As a tester, I want a clear message when a step's file has disappeared, so that the app keeps working.

**Why:** Bug B8, reproduced: selecting, copying or auto-fitting that step raises `FileNotFoundError`.

## Acceptance criteria
- [x] Given the file is gone, when the step is selected, then the preview says the screenshot file is missing and names it.
- [x] Given the file is gone, when the tester copies, auto-fits or duplicates it, then a message appears and nothing crashes.
- [x] Given the file is gone, when the tester replaces it, then nothing crashes and the step is repaired: marks are kept (so redactions aren't silently dropped) and the crop is removed (a kept crop could cut the new picture to a sliver).
- [x] Given the file is gone and the step has marks, when it is replaced, then a message tells the tester to check the marks and redaction boxes (a different-sized picture can leave a box in the wrong place).
- [x] Given the file is gone, then its caption and notes can still be edited.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_editor.py (the step loading part)
- src/snapdoc/gui/step_flow.py
- tests/test_step_editor.py
- tests/conftest.py
- src/snapdoc/document.py (`replace_image`)
- tests/test_document.py (the replace tests)

## Files to change
- src/snapdoc/gui/step_editor.py
- src/snapdoc/gui/step_flow.py
- tests/test_missing_image.py (new)
- src/snapdoc/document.py (added with the owner's approval)
- tests/test_document.py (added with the owner's approval)

## Tests to add
- `test_select_missing_file`, `test_actions_on_missing_file` (copy, auto-fit, duplicate), `test_replace_repairs_missing_file`, `test_replace_missing_file_with_marks_warns`, `test_replace_missing_file_keeps_marks_drops_crop`.

## Ready-to-paste prompt
```
Do card 125 (docs/tasks/125-missing-file-while-open.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/125-missing-file-while-open.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: a missing screenshot file shows a message instead of an error (card 125)".
```
