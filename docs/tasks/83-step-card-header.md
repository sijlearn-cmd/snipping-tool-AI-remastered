# 83 · Step heading, growing caption and result chip

role: frontend
depends: —
size: M

**Story:** As a tester, I want each step to read like a step card — "Step 2", the caption in a box that grows, and the result as a coloured chip next to it — so that long captions stay visible and the result is easy to see.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U5, U6)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U5 (one-line caption under the image scrolls out of sight) and U6 (Pass/Fail are small buttons at the bottom edge). `step_editor.py` is 305 lines (over the 300 guideline), so the new parts go in a new file and the editor gets shorter.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/step_header.py`: `StepHeader(QWidget)` with a "Step N of M" heading (`set_role(…, "title")` or the nearest type role), a caption `QPlainTextEdit` that grows from 1 to 3 lines then scrolls (Enter finishes editing; no new lines, so exports don't change), and a result chip group (Pass / Fail / Blocked; the lit one filled in the theme's `success` / `danger` / `warning`; click again to clear). It keeps the editor's signals (`captionEdited`, `statusChanged`) and the existing status shortcuts. `StepEditor` puts it **above** the preview and drops its own caption line and status buttons; Expected/Actual stay in the result bar.

## Acceptance criteria
- [ ] Given step 2 of 5, then the heading reads "Step 2 of 5" above the screenshot.
- [ ] Given a 200-character caption, then the box shows 3 lines without a horizontal scroll; given a short caption, it is one line high.
- [ ] Given the caption box has focus, when Enter is pressed, then no new line is added and `captionEdited` has fired with the text.
- [ ] Given the tester clicks Fail, then the Fail chip fills with the `danger` colour and `statusChanged("fail")` fires; clicking it again clears the status.
- [ ] Given a theme switch, then the chips repaint with the new tokens (colour-guard test green).
- [ ] Given `step_editor.py`, then it is shorter than 300 lines after the change (existing editor tests stay green).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_editor.py (`__init__` caption part, `_result_bar`, `_on_status_clicked`, `_show_status`, `set_step`)
- src/snapdoc/gui/theme.py (`set_role`, `TYPE_SCALE`, status tokens)
- src/snapdoc/model.py (`STEP_STATUSES`)

## Files to change
- src/snapdoc/gui/step_header.py (new)
- src/snapdoc/gui/step_editor.py
- tests/test_step_header.py (new)
- tests/test_step_editor.py

## Tests to add
- `tests/test_step_header.py`: `test_heading_step_of_total`, `test_caption_grows_to_three_lines`, `test_enter_finishes_without_newline`, `test_chip_toggle_and_colour`, `test_retint`; `tests/test_step_editor.py`: `test_header_above_preview`

## Ready-to-paste prompt
```
Do card 83 (docs/tasks/83-step-card-header.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/83-step-card-header.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: step heading, growing caption and result chip (card 83)".
```
