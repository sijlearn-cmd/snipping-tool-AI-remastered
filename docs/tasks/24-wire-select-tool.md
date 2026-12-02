# 24 · Wire the Select tool into the window

**Why:** Card 09 added the Select tool, but the window never applied its edits (outline only).

**Status:** in review  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 09  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md, changes/09-select-move-delete.md

## Files to change
- src/snapdoc/gui/step_editor.py, src/snapdoc/gui/step_flow.py, tests/test_gui.py

## Steps
1. `StepEditor.refresh()` calls `preview.set_marks(step.annotations)`.
2. `StepEditor` re-emits `annotationMoved` / `annotationDeleted`.
3. `StepFlow` handlers call `Document.move_annotation` / `remove_annotation`, refresh the editor, autosave.
   (In `step_flow.py`, not `main_window.py`: the window only wires.)

## Acceptance criteria
- [x] Select a mark and drag it: it moves and is saved
- [x] Delete removes only that mark, never the step
- [x] Changes survive reopening the session
- [x] ruff, ruff format, mypy, pytest pass; no file over 1000 lines
