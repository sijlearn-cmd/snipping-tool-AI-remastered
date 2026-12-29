# 129 · Multi-line Expected and Actual boxes

role: frontend
depends: —
size: S

**Story:** As a tester who pastes error logs, I want Expected and Actual to hold several lines, so that the log stays readable in the report.

**Why:** Both are one-line fields today. Card 121 already made long, multi-line notes safe in reports.

## Acceptance criteria
- [x] Given pasted text with line breaks, then the box keeps them, saves them and they show in the report.
- [x] Given the cursor is in a box, when Tab is pressed, then focus moves on (no tab character).
- [x] Given the cursor is in a box, then letter keys type text and pick no mark-up tool.
- [x] Given a short note, then the box is about two lines high and grows to a limit, then scrolls.
- [x] Given an existing session, then its notes show unchanged.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_details.py
- src/snapdoc/gui/step_header.py (`CaptionEdit`, as the pattern to copy)
- tests/test_step_editor.py (placeholder test)
- tests/test_markup_bar.py (the notes lines)
- tests/test_gui.py (the `notes[` lines)

## Files to change
- src/snapdoc/gui/step_details.py
- tests/test_step_details.py
- tests/test_step_editor.py, tests/test_markup_bar.py, tests/test_gui.py (only lines that read a note box's text)

## Tests to add
- `test_note_keeps_line_breaks`, `test_tab_leaves_note`, `test_note_height_grows_to_limit`.

## Ready-to-paste prompt
```
Do card 129 (docs/tasks/129-multiline-notes.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/129-multiline-notes.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: multi-line Expected and Actual boxes (card 129)".
```
