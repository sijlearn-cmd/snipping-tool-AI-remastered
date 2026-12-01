# 19 · Copy step image to clipboard

**Why:** Paste evidence straight into Jira, Teams or a bug tracker.

**Size:** S  ·  **Depends on:** card 09

## Files to read
- CLAUDE.md
- gui/main_window.py — step list context/shortcuts
- core/render.py — `render` signature

## Files to change
- gui/main_window.py (Copy action, Ctrl+C on the list, right-click menu)
- gui/step_list.py (context menu)

## Steps
1. Copy puts the **rendered** image (with annotations) on the clipboard via QGuiApplication.clipboard().setImage.
2. Right-click a step: Copy image, Copy caption, Delete.

## Acceptance criteria
- [ ] Ctrl+C on a selected step copies the annotated image
- [ ] Paste works in Paint/Word
- [ ] Context menu items work
- [ ] `pytest -q` passes

## Tests to add
- GUI smoke test: after copy, clipboard image has the step's size (offscreen platform).

## Ready-to-paste prompt
```
Work on docs/tasks/19-copy-to-clipboard.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 19: Copy step image to clipboard".
```
