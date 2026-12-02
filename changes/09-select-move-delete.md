# Card 09 · Select, move and delete one mark

## What changed
- `imaging/hit.py` (new, no Qt): `hit_test` (top-most mark under a point; filled marks anywhere inside,
  outline marks near their edge), `bounds`, `moved` (returns a shifted copy via `dataclasses.replace`).
- `Document.move_annotation` / `remove_annotation`: change one mark; the step is never touched.
- `SelectTool` in `gui/tools.py` (added to `default_tools()`, so it gets a "Select" button): click selects,
  drag records a move, empty click deselects.
- `Preview`: `set_marks()`, signals `annotationMoved(index, dx, dy)` and `annotationDeleted(index)`,
  a dashed selection outline that follows the drag, Delete/Backspace removes, Esc deselects.
- Tests: new `tests/test_hit.py`, extra case in `tests/test_document.py`. 230 tests pass; ruff, format, mypy clean.

## Not done (needs a follow-up card)
The card only lists four files, so the window is **not wired yet**. Still to do, in `gui/step_editor.py`
and `gui/main_window.py` (which is at the 300-line limit, so move something out first):
1. `StepEditor.refresh()` calls `self.preview.set_marks(self.step.annotations)`.
2. StepEditor re-emits `annotationMoved` / `annotationDeleted`.
3. MainWindow handlers call `doc.move_annotation` / `doc.remove_annotation`, autosave, and refresh.
Until then the Select button shows a selection outline but edits are not applied to the document.
Badge, text and redact marks (cards 07/08) are not in this branch; add them to `hit.py` when they land.

## Notes for the container
Environment needed `libegl1 libxkbcommon0 libgl1` and `mypy --python-version 3.12`. The `developer` agent file
(`.claude/agents/developer.md`) does not exist in the repo, and the playbook repo was not attached/cloned.
