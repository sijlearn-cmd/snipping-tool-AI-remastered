# 14 · Copy step image (with marks) to the clipboard

**Why:** Paste evidence straight into Jira, Teams or a bug ticket.

**Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Faster capture

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_list.py
- src/snapdoc/imaging/render.py — `render_step`
- src/snapdoc/gui/qt_utils.py

## Files to change
- src/snapdoc/gui/step_list.py (right-click menu: Copy image, Copy caption, Delete; Ctrl+C)
- src/snapdoc/gui/step_flow.py (handler: `QGuiApplication.clipboard().setImage(...)`)

## Steps
1. Copy the rendered image (`render_step(step)`, marks and operations included).
2. Right-click menu on a step; Ctrl+C when the list has focus.
3. `gui/main_window.py` has one job, wiring: put new handler logic in the `gui/*_flow.py` module for that job (capture → `capture_flow.py`, step edits → `step_flow.py`, or a new one) and keep only the `ActionSpec` + one-line mapping in main_window.

## Acceptance criteria
- [x] Ctrl+C copies the marked-up image; pasting into Paint or Word works
- [x] The context menu actions work
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_gui.py`: after copy, the clipboard image has the rendered size (offscreen).

## Ready-to-paste prompt
```
Work on docs/tasks/14-copy-to-clipboard.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/14-copy-to-clipboard.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
