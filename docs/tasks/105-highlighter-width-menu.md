# 105 · Width menu sets the right width on a highlighter stroke

role: frontend
depends: 101
size: S

**Story:** As a tester, I want the width menu to give a selected highlighter stroke the same thickness the pen draws, so that picking "Medium" on a stroke does not shrink it to a thin line.
**Role:** frontend · **Size:** S · **Depends on:** 101 · **Roadmap item:** Round 11 follow-up (card 101 gap)

**Why:** Card 101's session found that with a Marker (highlighter stroke) selected, choosing a width from the menu sets the raw 2-10 px line width on the mark. The pen scales the line width by `MARKER_WIDTH_SCALE` (4.5), so Medium (4) draws 18 px (`colours.py:60-65`, see the helper next to it). The restyle path is `colour_bar.widthPicked` then `step_editor._restyle_selected` (`step_editor.py:95`, `:211`).

**How (our own choice; the developer may change details, not the criteria):**
- Convert the picked width with the helper in `colours.py` when the selected mark is a marker stroke, in one place (the restyle path), so lines, boxes and the highlight box stay as they are.
- Show the current stroke's width back in the menu by the reverse of the same conversion, so the check mark sits on the right preset.

## Acceptance criteria
- [x] Given a marker stroke is selected, when the tester picks Medium, then the stroke's width equals what the pen draws for Medium (18 px).
- [x] Given a marker stroke is selected, then the width menu shows the matching preset as chosen.
- [x] Given a line, box or highlight box is selected, then width picking works exactly as before.
- [x] Error case: given a width that matches no preset, then no preset shows as chosen and nothing crashes.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/colours.py (lines 45-70 only)
- src/snapdoc/gui/colour_bar.py (`widthPicked`, `set_width`, selection display)
- src/snapdoc/gui/step_editor.py (`_restyle_selected`, around lines 95 and 211)

## Files to change
- src/snapdoc/gui/colour_bar.py
- src/snapdoc/gui/step_editor.py
- tests/test_colour_bar.py
- tests/test_step_editor.py

## Tests to add
- `tests/test_colour_bar.py`: `test_marker_width_menu_shows_preset`, `test_other_marks_width_unchanged`, `test_unmatched_width_no_check`.
- `tests/test_step_editor.py`: `test_restyle_marker_width_scaled`.

## Ready-to-paste prompt
```
Do card 105 (docs/tasks/105-highlighter-width-menu.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/105-highlighter-width-menu.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: width menu sets the right width on a highlighter stroke (card 105)".
```
