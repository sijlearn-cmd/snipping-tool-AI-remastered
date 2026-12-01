# 10 · Annotation toolbar: tool buttons, colour picker, recent colours, stroke width

**Why:** Choosing a tool and colour must be one click; highlight colour too.

**Size:** S  ·  **Depends on:** card 03, card 08

## Files to read
- CLAUDE.md
- gui/main_window.py — `_build_body` (middle column)
- gui/theme.py

## Files to change
- core/colours.py (new: recent-colour list)
- gui/annotation_tools.py (new: AnnotationToolbar widget)
- gui/main_window.py (place toolbar above the preview)
- tests/test_colours.py (new)

## Steps
1. core/colours.py: `RecentColours(max=8)` with `use(hex)` (moves to front, de-dupes, normalises case), `to_list()/from_list()`; `DEFAULT_PALETTE` (red, orange, yellow, green, blue, purple, black, white) and `HIGHLIGHT_PALETTE` (yellow, green, pink, blue at ~40% alpha).
2. AnnotationToolbar: checkable tool buttons (Select, Rect, Ellipse, Arrow, Line, Highlight, Badge, Text, Blur — later cards enable them), a colour button opening QColorDialog, a row of recent swatches (one click = set colour), highlight swatches (one click = highlight colour), stroke width spin 1–20.
3. Signals: `toolChanged(str)`, `colourChanged(str)`, `highlightColourChanged(str)`, `widthChanged(int)`. Recent colours saved in QSettings.

## Acceptance criteria
- [ ] Picking a colour adds it to the recent swatches (max 8, newest first)
- [ ] Clicking a highlight swatch changes the highlight colour in one click
- [ ] Recent colours survive restart
- [ ] `pytest -q` passes

## Tests to add
- test_colours.py: ordering, de-dupe, max length, case normalisation, serialisation.

## Ready-to-paste prompt
```
Work on docs/tasks/10-colour-picker.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 10: Annotation toolbar: tool buttons, colour picker, recent colours, stroke width".
```
