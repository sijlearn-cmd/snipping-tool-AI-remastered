# 128 · Undo deleting a step

role: frontend
depends: 123, 125, 126
size: M

**Story:** As a tester, I want to take back a deleted step, so that one wrong key press doesn't lose evidence.

**Why:** Bug B4, reproduced: one step deletes with no confirmation and no undo, and the selection jumps to step 1. Undo is preferred over a confirmation box (our own choice; a common best practice in UI design).

## Acceptance criteria
- [ ] Given a deleted step, then an "Undo delete" button shows on the step list; clicking it puts the step back at its old position with caption, result, notes and marks.
- [ ] Given several steps deleted together, then one click restores them all in order.
- [ ] Given a delete, then the selection moves to the next step (or the previous one at the end).
- [ ] Given another session is opened or a new one started, then the button is gone.
- [ ] Given a delete of several steps, then the confirmation question still appears, as today.
- [ ] Each new test was seen to fail before the change (say so in the PR).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/document.py (`remove`)
- src/snapdoc/gui/step_flow.py (`delete_steps`, `refresh`, `connect`)
- src/snapdoc/gui/step_list.py (`StepListPanel`)
- tests/test_document.py
- tests/test_step_list.py

## Files to change
- src/snapdoc/document.py
- src/snapdoc/gui/step_flow.py
- src/snapdoc/gui/step_list.py
- tests/test_document.py, tests/test_step_list.py

## Tests to add
- `test_restore_removed_steps`, `test_undo_delete_button`, `test_selection_after_delete`, `test_undo_cleared_on_new_session`.

## Ready-to-paste prompt
```
Do card 128 (docs/tasks/128-undo-delete-step.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/128-undo-delete-step.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: undo deleting a step (card 128)".
```
