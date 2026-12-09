# 65 · Redaction review: proposals in memory, accepted as marks (no UI)

role: backend
depends: 64
size: S

**Story:** As a tester, I want suggested redactions I can accept or drop one by one, so that nothing is hidden or left
visible without my say.
**Role:** backend · **Size:** S · **Depends on:** 64 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G4, points 2 and 4. Proposals live only in memory, so the
found text is never written to `session.json`. Accepted ones become ordinary Redact marks in **black** mode: pixelate and
blur keep some of the original pixels, black keeps none.

## Acceptance criteria
- [ ] `src/snapdoc/redaction_review.py`: `Review(step_id, findings)` with `proposals` (finding + `accepted`, default True),
      `toggle(i)`, `accept_all()`, `reject_all()`, `hit(x, y) -> int | None` (the proposal under an image point, topmost
      first), `counts() -> tuple[int, int]` (accepted, total) and `to_marks(pad=2) -> list[Redact]`.
- [ ] Given 3 findings, then 3 are accepted; after `toggle(1)`, `counts()` is (2, 3) and `to_marks()` returns 2 Redact
      marks with `mode == "black"`, each 2 px bigger on every side and never below x 0 or y 0.
- [ ] Given a point inside the second finding only, then `hit` returns 1; outside all, None.
- [ ] Given `Document.add_annotations(step_id, marks)` with 3 marks, then the step has 3 more marks and **one** undo
      removes all three; given an empty list, nothing changes and no undo step is recorded.
- [ ] Given a step whose review has accepted proposals added, when the session is saved, then `session.json` holds the
      marks' rectangles and no finding text.
- [ ] `redaction_review.py` imports no Qt and is under 150 lines.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/sensitive.py (`Finding` only)
- src/snapdoc/imaging/annotations.py (`Redact` only)
- src/snapdoc/document.py (`add_annotation`, `record_snapshot`, `undo`)

## Files to change
- src/snapdoc/redaction_review.py (new)
- src/snapdoc/document.py (add `add_annotations`: one snapshot, then append all)
- tests/test_redaction_review.py (new)
- tests/test_document.py (add_annotations tests)

## Tests to add
- `tests/test_redaction_review.py`: `test_all_accepted_by_default`, `test_toggle_and_to_marks_black_padded`, `test_hit`,
  `test_session_has_no_finding_text`
- `tests/test_document.py`: `test_add_annotations_single_undo`, `test_add_annotations_empty_is_noop`

## Ready-to-paste prompt
```
Do card 65 (docs/tasks/65-redaction-review-model.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/65-redaction-review-model.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: redaction review model (card 65)".
```
