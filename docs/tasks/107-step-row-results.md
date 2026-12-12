# 107 · Pass / Fail / Blocked buttons on every step row

role: frontend
depends: —
size: M

**Story:** As a tester checking a run of 20 steps, I want each row in the step list to show its whole caption and its own Pass / Fail / Blocked buttons, so that I can mark results without opening every step.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Round 12: makeover (R2)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) T3, T4. Captions stop after two lines with "…", and status is a coloured dot only. Colour must not be the only way to show status **[Standard: WCAG 2.2 SC 1.4.1]**; targets at least 24 × 24 px **[Standard: WCAG 2.2 SC 2.5.8]**.

**How (our own choice; the developer may change details, not the criteria):**
- Each row: thumbnail, "Step N", the caption wrapped to at most 3 lines (`CAPTION_LINES = 3`), then three small buttons **✓ Pass**, **✕ Fail**, **–** (Blocked, with a tooltip) at least 28 px high. The current status button is filled with its theme colour (`STATUS_TOKENS`); the others are outlined. Clicking the filled one clears it.
- `StepListPanel` emits a new signal `statusRequested(str, str)` (step id, status or ""); `StepFlow` connects it to `Document.set_status`, refreshes the row and, if it is the open step, the editor's result chips.
- With the list focused: **P**, **F**, **B** set the status of the current step; **0** clears it.
- Keep drag-to-reorder, multi-select and the right-click menu working.

## Acceptance criteria
- [ ] Given a step with a 3-line caption, then the row shows all 3 lines; a longer caption ends with "…" on line 3 and the tooltip shows it in full.
- [ ] Given a step with no status, when the tester clicks **Fail** on its row, then `Document` stores "fail", the button fills red and the open step's result chips show Fail.
- [ ] Given a step marked Pass, when the tester clicks **Pass** again, then the status is cleared.
- [ ] Given the list has focus, when the tester presses **P**, then the current step is marked Pass.
- [ ] Given the caption field has focus, when the tester types "p", then no status changes.
- [ ] Given rows are dragged to a new order, then each row keeps its own status.
- [ ] Error case: given the session folder can't be written, when a status is set, then the app shows the save error it shows today and the row stays as it was.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_list.py
- src/snapdoc/gui/step_flow.py (`__init__` wiring, `on_status_changed`, `refresh` only)
- src/snapdoc/document.py (`set_status` only)
- src/snapdoc/gui/theme.py (`STATUS_TOKENS`, `SPACING` only)

## Files to change
- src/snapdoc/gui/step_list.py
- src/snapdoc/gui/step_flow.py
- tests/test_step_list.py
- tests/test_step_row_results.py (new: the wiring to `Document`)

## Tests to add
- `tests/test_step_list.py`: `test_caption_three_lines`, `test_long_caption_tooltip`, `test_row_buttons_min_size`, `test_click_filled_status_clears`, `test_letter_keys_set_status`, `test_letter_keys_ignored_in_caption`.
- `tests/test_step_row_results.py`: `test_row_fail_updates_document_and_editor`, `test_reorder_keeps_status`, `test_save_error_leaves_row`.

## Ready-to-paste prompt
```
Do card 107 (docs/tasks/107-step-row-results.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/107-step-row-results.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Pass / Fail / Blocked buttons on every step row (card 107)".
```
