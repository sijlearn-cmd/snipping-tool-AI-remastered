# 126 · The Blocked button is never cut off

role: frontend
depends: —
size: S

**Story:** As a tester on a small or split screen, I want all three result buttons visible on each row.

**Why:** Bug B6, reproduced at 1024 px window width.

## Acceptance criteria
- [x] Given a window 1024 px wide, then Pass, Fail and Blocked are fully visible on every row.
- [x] Given the list is dragged as narrow as it goes, then the three buttons are still fully visible.
- [x] Given a wide window, then the rows look as they do today.
- [x] Each new test was seen to fail before the change (say so in the PR). The wide-window guard test passed before, as it guards unchanged behaviour.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_list.py (`row_button_rects`, panel widths)
- tests/test_step_row_results.py

## Files to change
- src/snapdoc/gui/step_list.py
- tests/test_step_row_results.py

## Tests to add
- `test_buttons_inside_row_at_minimum_width`. Attach before/after pictures with `python scripts/render_ui.py`.

## Ready-to-paste prompt
```
Do card 126 (docs/tasks/126-blocked-button-fits.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/126-blocked-button-fits.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: keep the Blocked button on screen (card 126)".
```
