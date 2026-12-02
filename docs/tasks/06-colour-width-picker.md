# 06 · Mark colour picker, recent colours, one-click highlight colour, stroke width

**Why:** Today Box is always red and Highlight always yellow; testers need to pick and reuse colours in one click.

**Status:** done  ·  **Size:** S  ·  **Depends on:** card 05  ·  **Roadmap item:** Annotate

## Files to read
- CLAUDE.md
- src/snapdoc/gui/tools.py
- src/snapdoc/gui/step_editor.py — the tool bar part of `__init__`

## Files to change
- src/snapdoc/colours.py (new, no Qt: `RecentColours`, palettes)
- src/snapdoc/gui/tools.py (tools read a shared `Style(color, highlight_color, width)`)
- src/snapdoc/gui/colour_bar.py (new widget: swatches, "More…" QColorDialog, width spin)
- src/snapdoc/gui/step_editor.py (add the bar)

## Steps
1. `colours.py`: `RecentColours(max=8)` with `use(hex)` (moves to front, removes duplicates, lower-case), `to_list/from_list`; `PALETTE` (8 colours) and `HIGHLIGHT_PALETTE` (yellow, green, pink, blue).
2. Tools take colour and width from a `Style` object instead of fixed defaults; Highlight uses `highlight_color`.
3. ColourBar: one click on a swatch sets the colour; one click on a highlight swatch sets the highlight colour; width 1–20. Recent colours are saved in QSettings.

## Acceptance criteria
- [x] A new Box uses the chosen colour and width
- [x] One click changes the highlight colour
- [x] Recent colours: newest first, max 8, kept after restart
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_colours.py`: ordering, duplicates, max length, case, serialisation.
- `tests/test_gui_tools.py`: a tool with a blue Style makes a blue Box.

## Ready-to-paste prompt
```
Work on docs/tasks/06-colour-width-picker.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
