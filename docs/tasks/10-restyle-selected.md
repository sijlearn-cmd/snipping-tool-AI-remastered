# 10 · Change colour and width of the selected mark

**Why:** Per-shape colour: fix one arrow's colour in one click without redrawing it.

**Size:** S  ·  **Depends on:** card 06, card 09  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- src/snapdoc/gui/colour_bar.py
- src/snapdoc/gui/step_editor.py
- src/snapdoc/document.py — annotation methods

## Files to change
- src/snapdoc/document.py (`restyle_annotation(step_id, index, color=None, width=None)`)
- src/snapdoc/gui/step_editor.py (connect ColourBar to the selection)
- src/snapdoc/gui/colour_bar.py (show the selected mark's colour/width)

## Steps
1. With a mark selected, clicking a swatch or changing the width updates that mark (only fields the mark has).
2. With nothing selected, changes affect only the next mark.

## Acceptance criteria
- [ ] Select a mark, click a swatch: it changes colour immediately and is saved
- [ ] Width applies to the selected mark
- [ ] New marks use the bar's current colour
- [ ] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_document.py`: restyle changes only the given fields and ignores marks without `width`.

## Ready-to-paste prompt
```
Work on docs/tasks/10-restyle-selected.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/10-restyle-selected.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
