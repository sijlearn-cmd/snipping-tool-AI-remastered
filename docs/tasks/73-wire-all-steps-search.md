# 73 · Wire the all-steps sensitive-data search

role: frontend
depends: 71, 69
size: S

**Story:** As a tester, I want **Find sensitive data on all steps** in the mark-up ⋯ menu to actually check every step and
black out what I select, so that I don't have to run the check step by step on a 20-step report.
**Role:** frontend · **Size:** S · **Depends on:** 71, 69 · **Roadmap item:** — (Round 9 follow-up: privacy and text, gap G4 point 3)

**Why:** card 71 built the all-steps search inside `gui/redaction_flow.py` (`find_all`, `next_step`, `redact_all`), but
nobody gives it the steps or handles its result. `RedactionFlow.steps_provider` and `RedactionFlow.goto_step` stay `None`,
so `find_all()` sees an empty list, and `allRedactionsAccepted` has no listener (CLAUDE.md "Card 71 gap").

**How (our own choice):** `gui/step_flow.py` is 316 lines, over the 300-line guideline (`docs/ARCHITECTURE.md` rule 5:
split by job, not by squeezing). So the wiring goes in a **new small file**, `gui/redaction_wiring.py`, with one job: connect
the editor's `RedactionFlow` to the document and the step list. `step_flow.py` is not changed.
- `connect(window)` sets `flow = window.editor.redaction_flow`; `flow.steps_provider = lambda: list(window.doc.steps)`;
  `flow.goto_step` selects that step in the list (e.g. `window.step_flow.refresh(step_id)`, which calls
  `StepListPanel.set_steps(..., current)` and so emits `currentChanged`); and connects `flow.allRedactionsAccepted` to
  `on_all_redactions(window, batch)`.
- `on_all_redactions` calls `window.doc.add_annotations(step_id, marks)` once per `(step_id, marks)` in the batch (one undo
  step per step), skips ids no longer in the document, then refreshes the editor and list labels and calls
  `window.save_session()` **once** at the end.
- `main_window.py` calls `redaction_wiring.connect(self)` right after `self.step_flow.connect()` in `_build_body` (one line +
  one import).

## Acceptance criteria
- [ ] Given a session with 3 steps and the fake OCR engine finding an email on steps 1 and 3, when the tester picks
      **Find sensitive data on all steps**, then all 3 steps are checked and the bar reads
      "Sensitive data: 2 found on 2 of 3 steps" (the search no longer sees an empty list).
- [ ] Given that review, when the tester presses **Next step ›**, then the step list selects step 3 and the editor shows it
      with its proposals.
- [ ] Given **Redact all selected**, then steps 1 and 3 each get a black Redact mark, step 2 is unchanged, and
      `Document.undo(step_id)` on step 1 removes its mark in one go (one undo step per step).
- [ ] Given **Redact all selected** across 2 steps, then `save_session` is called exactly once (monkeypatched counter).
- [ ] Given a batch that names a step deleted during the review, then that entry is skipped and no error is raised.
- [ ] Given the window is built, then `editor.redaction_flow.steps_provider` and `goto_step` are set (not `None`).
- [ ] `docs/USER_GUIDE.md`: the two *(coming soon)* notes for the all-steps check (the menu item and the
      "Redact all selected / Next step ›" paragraph) are removed and the text describes it as working.
- [ ] `CLAUDE.md`: the "Card 71 gap" line is replaced by one line naming `gui/redaction_wiring.py` as where the all-steps
      search is wired; the OCR / sensitive data row of the "Where things live" table lists `gui/redaction_wiring.py`.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; the 300-line warning list doesn't grow.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/redaction_flow.py (lines 52-72 `RedactionFlow.__init__`, and `find_all`, `next_step`, `redact_all`)
- src/snapdoc/gui/step_flow.py (`StepFlow.connect`, `refresh`, `on_annotations_added` only)
- src/snapdoc/gui/main_window.py (`_build_body` only)
- tests/test_copy_text.py (the `window` fixture and fake-engine reset) and tests/test_redaction_flow.py (`_engine`, `_line`)
- docs/USER_GUIDE.md (the "Sensitive data" section only)

## Files to change
- src/snapdoc/gui/redaction_wiring.py (new)
- src/snapdoc/gui/main_window.py (one import, one call)
- tests/test_redaction_wiring.py (new)
- docs/USER_GUIDE.md, CLAUDE.md (one or two lines each, see the criteria)

## Tests to add
- `tests/test_redaction_wiring.py`: `test_window_sets_steps_provider_and_goto`, `test_find_all_checks_every_step`,
  `test_next_step_selects_step_in_list`, `test_redact_all_one_undo_per_step`, `test_redact_all_saves_once`,
  `test_deleted_step_in_batch_is_skipped`

## Ready-to-paste prompt
```
Do card 73 (docs/tasks/73-wire-all-steps-search.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Do not add to gui/step_flow.py (it is over the 300-line guideline): put the wiring in the new gui/redaction_wiring.py.
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/73-wire-all-steps-search.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: wire the all-steps sensitive-data search (card 73)".
```
