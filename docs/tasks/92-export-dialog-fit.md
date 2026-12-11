# 92 · Export dialog has room for every control

role: frontend
depends: —
size: S

**Story:** As a tester, I want the Export dialog to open big enough to show every field and drop-down arrow, so that I can set up my report without scrolling sideways or guessing what a cut-off box holds.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 1)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §1. The dialog opens about 640 x 570 px; the options column gets a horizontal scroll bar and the *Image quality* and *Template* arrows are hidden. Cause: no size is set, and the page sketch takes half the width (both have stretch 1).

**How (our own choice; the developer may change details, not the criteria):**
- `ExportDialog`: `resize()` to about 880 x 620 on first open, clamped to 90 % of the screen's available size; `setMinimumSize(720, 520)`.
- Layout stretch: format list fixed ~150 px, options stretch 3, sketch a fixed ~260 px column (`setFixedWidth`), so extra width goes to the form.
- Scroll area: `setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)`; the form's minimum width is honoured (`scroll.setMinimumWidth(form.minimumSizeHint().width() + scroll bar width)`).
- Remember the size in QSettings `export/dialog_size` and restore it (clamped to the screen).
- Format list: each item shows the same icon as the Export menu (`icons.icon("word")`, …), 32 px rows, theme colours (no hard-coded hex: the guard test).

## Acceptance criteria
- [x] Given a 1366 x 768 screen or larger, when the Export dialog opens for the first time, then no horizontal scroll bar shows and every combo box's arrow is fully inside the visible area.
- [x] Given the tester resizes the dialog and closes it, when it opens again, then it has the same size (never larger than the screen).
- [x] Given a screen smaller than the default size, when the dialog opens, then it fits on the screen (vertical scrolling is allowed, horizontal is not).
- [x] Given the format list, then each format shows its icon and name, and the current one is highlighted with the theme accent.
- [x] Error case: given a saved size larger than the current screen (e.g. after a monitor change), when it opens, then it is clamped to the screen.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/export_dialog.py
- src/snapdoc/gui/report_form.py (`_card`, `_field` only)
- src/snapdoc/gui/icons.py (`icon()` only)

## Files to change
- src/snapdoc/gui/export_dialog.py
- tests/test_export_dialog.py

## Tests to add
- `tests/test_export_dialog.py`: `test_no_horizontal_scroll_at_default_size` (scroll area's horizontal bar hidden, every `QComboBox` geometry inside the viewport), `test_size_remembered`, `test_size_clamped_to_screen`, `test_format_items_have_icons`.

## Ready-to-paste prompt
```
Do card 92 (docs/tasks/92-export-dialog-fit.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/92-export-dialog-fit.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: Export dialog has room for every control (card 92)".
```
