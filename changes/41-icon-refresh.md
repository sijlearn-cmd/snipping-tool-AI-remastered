## Changelog
- **Refreshed icons:** every toolbar button now has its own Fluent-style outline icon (Repeat, Record, Duplicate, Replace and Auto-fit no longer borrow another button's glyph), and the mark-up tools (select, box, ellipse, line, arrow, highlight, badge, text, redact, crop) have glyphs ready for the new tool strip.

## Learning
Drawing icons on a grid (card 41)
Icons are designed on a small 20 x 20 grid with a 2 px margin and scaled up (x 3.2) onto the 64 px canvas, so every glyph has the same size, stroke and breathing room. A tiny helper `g(x, y)` does the scaling, and tests check that no two icons look alike and none touches the edge.

## Lines for other docs (card 50 to apply)
- ARCHITECTURE.md / CLAUDE.md: mark-up tool glyphs live in `gui/tool_icons.py` (`DRAWERS`); `icons.icon()` looks in `icons._DRAWERS` then `tool_icons.DRAWERS`. Icons are drawn on a 20 px grid with `STROKE = 5`, `PAD = 2`; helpers `g/line/poly/box/circle/dot` in `icons.py`.
- USER_GUIDE.md: toolbar icons were redrawn; Repeat, Record, Duplicate, Replace and Auto-fit have their own icons.
- Note: `tool_icons` imports helpers from `icons`, and `icons.icon()` imports `tool_icons` lazily to avoid a circular import.
