# 07 · Numbered step badge and text label

**Why:** Badges link picture and caption ("click ①, then ②"); text labels explain a value inline.

**Status:** done  ·  **Size:** M  ·  **Depends on:** card 06  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md — recipe "Add an annotation type"
- src/snapdoc/imaging/annotations.py
- src/snapdoc/gui/tools.py

## Files to change
- src/snapdoc/imaging/annotations.py (`Badge(x, y, number, color, size)`, `Text(x, y, text, color, size)`)
- src/snapdoc/gui/tools.py (`PointTool`: one click places a mark)
- src/snapdoc/gui/step_editor.py (a small text box pops up for the Text tool)
- src/snapdoc/document.py (`next_badge_number(step_id)`)

## Steps
1. Badge: filled circle with a white centred number; one click places the next number for that step.
2. Text: click to place; type in a small QLineEdit over the preview; Enter commits, Esc cancels. Drawn with a semi-opaque background box so it reads on any screenshot.
3. Fonts: try DejaVuSans/Arial, fall back to Pillow's default (as in `samples/make_sample.py`).

## Acceptance criteria
- [x] Badges number 1, 2, 3… per step and continue after reopening
- [x] Text looks the same in the preview and the export
- [x] Empty text creates nothing
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_imaging.py`: round trip; badge pixel colour; text box drawn.
- `tests/test_document.py`: `next_badge_number`.

## Ready-to-paste prompt
```
Work on docs/tasks/07-badge-and-text.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/07-badge-and-text.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
