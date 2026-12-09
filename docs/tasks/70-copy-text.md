# 70 · Copy the text from a step

role: frontend
depends: 66, 69
size: S

**Story:** As a tester, I want to copy the text shown in a screenshot, so that I can paste an error message or ID into a bug
report without retyping it.
**Role:** frontend · **Size:** S · **Depends on:** 66, 69 · **Roadmap item:** — (Round 9: privacy and text, gap G4 point 5)

## Acceptance criteria
- [x] Given a step, when the tester right-clicks it in the step list, then **Copy text** sits after "Copy caption".
- [x] Given a step showing "Error 4012: session expired" (fake engine in tests), when **Copy text**, then the text is read off
      the UI thread (status bar "Reading text…") and the clipboard holds the lines in reading order, one per line; the status
      bar says "Copied 3 lines of text".
- [x] Given a step with a black redaction over an email, when **Copy text**, then the email is **not** in the clipboard: text is
      read from `render_step(step)` (marks and crop applied), never from the original file.
- [x] Given no text found, then the status bar says "No text found on this step" and the clipboard is unchanged.
- [x] Given text recognition is missing, then `ocr_setup.ensure_ocr` is called first (card 69).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_list.py (`_build_menu` and the signals)
- src/snapdoc/gui/step_flow.py (`copy_image`, `copy_caption`, and where their signals are connected)
- src/snapdoc/gui/ocr_setup.py, src/snapdoc/ocr.py (public functions only)

## Files to change
- src/snapdoc/gui/step_list.py (menu item + `copyTextRequested` signal)
- src/snapdoc/gui/step_flow.py (`copy_text`, worker, wiring)
- tests/test_copy_text.py (new)

## Tests to add
- `tests/test_copy_text.py`: `test_menu_has_copy_text`, `test_copies_lines_in_order`, `test_redacted_text_not_copied`,
  `test_no_text_message`, `test_missing_ocr_calls_setup`

## Ready-to-paste prompt
```
Do card 70 (docs/tasks/70-copy-text.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/70-copy-text.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: copy text from a step (card 70)".
```
