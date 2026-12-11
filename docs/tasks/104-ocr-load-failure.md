# 104 · A text-recognition pack that fails to load opens the setup dialog

role: frontend
depends: 94
size: S

**Story:** As a tester, I want *Find sensitive data* and *Copy text* to offer the setup dialog when the text-recognition files are found but cannot start, so that I never get a silent failure or a loop.
**Role:** frontend · **Size:** S · **Depends on:** 94 · **Roadmap item:** Round 11 follow-up (card 94 gap)

**Why:** Card 94's session found that callers skip the setup dialog when `ocr.available()` is true. That function only checks that the module can be *found*, not that it *loads* (`ocr.py:68`). A half-broken pack therefore skips the dialog and fails later. Callers: `step_flow.py:214`, `redaction_flow.py:115` and `:203`.

**How (our own choice; the developer may change details, not the criteria):**
- Keep `ocr.available()` cheap. Where a flow starts a search and the engine raises a load error, catch it once and open the card-94 setup dialog (repair path), instead of showing a plain error. Put the shared handling in `gui/ocr_setup.py` so the three callers do not repeat it.
- Never write found text to logs (CLAUDE.md privacy rule).

## Acceptance criteria
- [x] Given the pack is found but the engine fails to load, when the tester starts Find sensitive data, then the setup dialog opens with a clear "needs repair" message.
- [x] Given the same failure in Copy text and in the all-steps search, then the same dialog opens (one shared helper).
- [x] Given a healthy pack, then nothing changes and no dialog shows.
- [x] Error case: given the repair fails again, then the tester sees one clear message, not a loop.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/ocr_setup.py (`ensure_ocr` and the dialog text)
- src/snapdoc/gui/step_flow.py (around line 214 only)
- src/snapdoc/gui/redaction_flow.py (around lines 115 and 203 only)

## Files to change
- src/snapdoc/gui/ocr_setup.py
- src/snapdoc/gui/step_flow.py
- src/snapdoc/gui/redaction_flow.py
- tests/test_ocr_setup.py
- tests/test_redaction_flow.py (one test stubs the new repair dialog; found when it hung CI)

## Tests to add
- `tests/test_ocr_setup.py`: `test_load_failure_opens_setup`, `test_load_failure_in_copy_text`, `test_healthy_pack_no_dialog`, `test_repair_fails_once_no_loop`.

## Ready-to-paste prompt
```
Do card 104 (docs/tasks/104-ocr-load-failure.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/104-ocr-load-failure.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: a text-recognition pack that fails to load opens the setup dialog (card 104)".
```
