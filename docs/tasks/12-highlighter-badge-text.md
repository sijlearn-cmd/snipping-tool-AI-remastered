# 12 · Highlighter, numbered step badge and text label

**Why:** Badges link the picture to the caption ("click ①, then ②"); highlighter and text explain values.

**Size:** M  ·  **Depends on:** card 11

## Files to read
- CLAUDE.md
- core/render.py
- core/annotations.py
- gui/preview.py — drawing handlers

## Files to change
- core/render.py (draw highlight, badge, text)
- core/annotations.py (badge numbering)
- gui/preview.py (click-to-place badge/text, inline text entry)
- tests/test_render.py

## Steps
1. Highlight: semi-transparent filled rectangle using the highlight colour, drawn with an RGBA overlay (multiply-like look).
2. Badge: filled circle with white number; one click places the next number (`next_badge_number`); radius scales with stroke width.
3. Text: click to place, type in a small QLineEdit overlay, Enter to commit; Pillow draws text with a contrasting background box; font size from width.
4. Font: try DejaVuSans/Arial, fall back to Pillow default (same helper as samples).

## Acceptance criteria
- [ ] Badges number 1,2,3… per step and continue after reopening
- [ ] Highlight is see-through
- [ ] Text renders identically in preview and export
- [ ] `pytest -q` passes

## Tests to add
- Render tests: highlight pixel is blended (not opaque); badge numbers increment; text box is drawn.

## Ready-to-paste prompt
```
Work on docs/tasks/12-highlighter-badge-text.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 12: Highlighter, numbered step badge and text label".
```
