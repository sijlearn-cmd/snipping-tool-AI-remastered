# 118 · The quick card never loses a caption

role: frontend
depends: 117
size: S

**Story:** As a tester, I want the caption I typed to stay, whether I typed it in the main window or on the quick card, so that I don't have to write it twice.
**Role:** frontend · **Size:** S · **Depends on:** 117 · **Roadmap item:** — (bug: found in the live app check, 2026-12-28)

**Why (reproduced on 0.3.0):** two ways to lose text. (a) Capture, type a caption in the main window, then click Pass on the card: the caption becomes empty, because `QuickCard._finish` always writes its own (old) text. `_mark_up` does the same. (b) Type in the card, then capture again before pressing Enter: `_on_captured` closes the old card without saving its text.

**How (our own choice; the developer may change details, not the criteria):**
- The card remembers whether the tester edited its caption (`textEdited`, which program changes don't trigger) and writes the caption only then.
- One place saves the edited text, used by Pass, Fail, Enter, Mark up and any other close (new capture, recording, timeout). Undo capture saves nothing.
- Leaving an unedited caption alone also keeps its "Written from your click" source (`Document.set_caption` drops the source when the text changes).

## Acceptance criteria
- [ ] Given a caption typed in the main window and an untouched card, when the tester clicks Pass, Fail or Mark up on the card, then the caption stays and the result is saved.
- [ ] Given text typed in the card, when a new capture starts, then the first step keeps that text and the new step does not get it.
- [ ] Given text typed in the card, when the card times out or closes, then the text is saved.
- [ ] Given the tester clears the card's caption on purpose and presses Enter, then the caption is empty.
- [ ] Given Undo capture, then the step is removed and nothing is saved to another step.
- [ ] Error case: given the step was deleted while its card was open, when the card closes, then nothing fails.
- [ ] Each new test was seen to fail before the fix (say so in the PR).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/quick_card.py
- src/snapdoc/document.py (`set_caption` only)
- tests/test_quick_card.py (fixtures)

## Files to change
- src/snapdoc/gui/quick_card.py
- tests/test_quick_card.py

## Tests to add
- `tests/test_quick_card.py`: `test_untouched_card_keeps_window_caption` (Pass, Fail, Mark up), `test_card_text_saved_on_next_capture`, `test_card_text_saved_on_timeout`, `test_clearing_caption_on_card`, `test_undo_saves_nothing`, `test_close_after_step_deleted`.

## Ready-to-paste prompt
```
Do card 118 (docs/tasks/118-quick-card-keeps-captions.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/118-quick-card-keeps-captions.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: the quick card never loses a caption (card 118)".
```
