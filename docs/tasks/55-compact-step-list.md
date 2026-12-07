# 55 · Step list and editor: compact rows, 2-line captions, icons follow the theme

role: frontend
depends: —
size: M

**Story:** As a tester with 10-50 steps, I want compact step rows with short captions and clear header icons, so
that I see more steps at once and can always find the step buttons.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** UI revamp (fixes)

**Why:** Step rows are 106 px tall with 160 × 96 thumbnails, long captions wrap to 4 lines and add a horizontal
scroll bar. The header icons are tinted once at start-up (`step_list.py:105`), so after a theme switch they are
dark on dark. The mockup has ~66 px rows, ~96 × 54 px thumbnails, 2-line captions, the image info on the zoom
row and short placeholders. Full requirement: [UI_FIX_REQUIREMENTS.md R1, gaps G3 G5 G8 G9](../UI_FIX_REQUIREMENTS.md#r1-make-the-built-ui-match-the-mockup);
pictures: [today](../design/round7-evidence/today-dark-open.png) vs [mockup](../design/ui-revamp-dark.png).

## Acceptance criteria
- [ ] Given the app started in light theme, when the user switches to dark (and back), then every step-header icon is re-tinted, and enabled icons have ≥ 3 : 1 contrast with their background (G3)
- [ ] Given a step with a 120-character caption, when listed, then its row shows at most 2 lines ending in "…", the full caption is the item's tooltip, and the list has **no horizontal scroll bar** (G5)
- [ ] Given thumbnails, then they are about 96 × 54 px (16:9, aspect kept) and rows about 66 px tall; the status dot still shows on the thumbnail in its theme colour (G5)
- [ ] Given a 1280 × 800 window and 10 steps, then at least 7 rows are fully visible (G5)
- [ ] Given the editor, then the image info ("1920 × 1080 · captured 10:42") sits on the left of the zoom row and the zoom buttons on the right, on one row (G8)
- [ ] Given the zoom buttons (−, +, Fit, 100%), then they are flat (`setFlat(True)`; card 54 styles `QPushButton:flat`) (G8)
- [ ] Given the Expected and Actual fields, then their placeholders are "Expected result" and "Actual result" (G9)
- [ ] Regression: drag to reorder, multi-select, Delete key, right-click menu and header buttons work as before; existing tests in `tests/test_step_list.py` pass
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R1 gaps G3, G5, G8, G9 only)
- src/snapdoc/gui/step_list.py
- src/snapdoc/gui/step_editor.py (outline first; the zoom row, `self.info` and the Expected/Actual fields only)
- src/snapdoc/gui/theme.py (`current_tokens` only; how a theme change is announced, if anything)
- tests/test_step_list.py (fixtures only)

## Files to change
- src/snapdoc/gui/step_list.py (thumbnail and row size, eliding, `retint()` for header icons called on theme change)
- src/snapdoc/gui/step_editor.py (info + zoom on one row, flat zoom buttons, placeholders)
- tests/test_step_list.py
- tests/test_step_editor.py (new)

## Steps
1. Write the failing tests first (row height, no horizontal scroll bar, re-tint).
2. Eliding to 2 lines: a small `QStyledItemDelegate`, or elide the text with `QFontMetrics` when the item is set. Keep it in `step_list.py`.
3. For the re-tint, follow how the main toolbar re-tints its icons on a theme change (read only that part of
   `main_window.py` if needed, and add it to "Files to read"). If `main_window.py` must call `steps_panel.retint()`,
   that one line is allowed; say so in the note.
4. If `step_list.py` passes 300 lines, put the delegate in `gui/step_delegate.py` (same job, new file).

## Tests to add
- `tests/test_step_list.py`: `test_header_icons_retint_on_theme_change`, `test_long_caption_elides_to_two_lines_with_tooltip`,
  `test_no_horizontal_scrollbar`, `test_compact_row_and_thumbnail_size`, `test_status_dot_still_drawn`.
- `tests/test_step_editor.py`: `test_info_and_zoom_share_one_row`, `test_zoom_buttons_are_flat`, `test_short_placeholders`.

## Ready-to-paste prompt
```
Do card 55 (docs/tasks/55-compact-step-list.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/55-compact-step-list.md (not CHANGELOG.md, not the board),
attach before/after pictures from scripts/render_ui.py (card 57) in both themes to the PR,
and open a PR titled "fix: compact step list, 2-line captions, icons follow the theme (card 55)".
```
