# 71 · Find sensitive data on every step at once

role: frontend
depends: 68, 69
size: M

**Story:** As a tester with a 20-step run, I want to check every step for sensitive data in one go and redact what I select
on all of them, so that the same email or token isn't left visible on step 14.
**Role:** frontend · **Size:** M · **Depends on:** 68, 69 · **Roadmap item:** — (Round 9: privacy and text, gap G4 point 3)

## Acceptance criteria
- [ ] Given a session with 5 steps, when the tester picks **Find sensitive data on all steps** in the mark-up ⋯ menu, then each
      step is read off the UI thread with progress in the status bar ("Checking step 3 of 5…") and a **Cancel** on the bar.
- [ ] Given findings on 2 of 5 steps, then the bar reads "Sensitive data: 4 found on 2 of 5 steps" with **Redact all
      selected**, **Next step ›** and **Dismiss**; the editor shows the first step with findings and its proposals.
- [ ] Given the all-steps review, when the tester moves to another step, then that step's proposals show (they are no longer
      dropped as in card 68); toggles are kept per step.
- [ ] Given **Redact all selected**, then every step gets its selected proposals as black Redact marks, one undo step per
      step, the session autosaves once, and the bar goes away.
- [ ] Given the same value (same text, ignoring case and spaces) on 3 steps, then all 3 are proposed (the per-step search
      already finds them; a test proves it with the fake engine).
- [ ] Given **Cancel** during the search, then steps already checked keep their proposals and the rest have none.
- [ ] `redaction_review.summary(reviews) -> tuple[int, int, int]` (findings, steps with findings, selected) is pure and tested.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/redaction_flow.py
- src/snapdoc/redaction_review.py

## Files to change
- src/snapdoc/gui/redaction_flow.py
- src/snapdoc/redaction_review.py (`summary`)
- tests/test_redaction_flow.py
- tests/test_redaction_review.py

## Tests to add
- `tests/test_redaction_flow.py`: `test_all_steps_progress_and_summary`, `test_step_change_keeps_all_steps_review`,
  `test_redact_all_selected_one_undo_per_step`, `test_same_value_on_three_steps`, `test_cancel_keeps_checked_steps`
- `tests/test_redaction_review.py`: `test_summary_counts`

## Ready-to-paste prompt
```
Do card 71 (docs/tasks/71-sensitive-data-all-steps.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/71-sensitive-data-all-steps.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: find sensitive data on all steps (card 71)".
```
