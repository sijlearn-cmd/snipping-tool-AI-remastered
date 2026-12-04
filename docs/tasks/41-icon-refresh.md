# 41 · Icon refresh: Fluent-style grid and new glyphs

**Why:** Five toolbar buttons reuse another button's icon (Repeat and Auto-fit look like Region, Record
like Full Screen, Duplicate like New, Replace like Import), and the mark-up tools have no icons at all.
Later cards need these glyphs.

**Status:** done  ·  **Role:** frontend  ·  **Size:** M  ·  **Depends on:** —  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want every button to have its own clear, modern icon, so that I can find
commands at a glance.

Design: [UI_SPEC §5](../UI_SPEC.md#5-spec-b-icon-style) and [ADR 0003](../adr/0003-ui-design-system.md) (icons stay drawn with QPainter).

## Acceptance criteria
- [x] Given `icons.NAMES`, then it keeps every existing name and adds `repeat`, `record`, `duplicate`, `replace`, `auto-fit`, `capture-options`, `export`, `more`, `undo`, `redo`, `clear-marks`, `reset-crop`
- [x] Given `tool_icons.NAMES` (new module), then it is `select`, `box`, `ellipse`, `line`, `arrow`, `highlight`, `badge`, `text`, `redact`, `crop`, and `icons.icon(name, colour)` returns a non-null icon for each of them
- [x] Given any two names across both tables, when drawn in the same colour, then their pixels differ (no copy-pasted glyphs)
- [x] Given any icon drawn on the 64 × 64 canvas, then no opaque pixel lies in the outer 4 px (the 2 px padding of the 20 px grid, less anti-aliasing), and the pen is `STROKE = 5` with round caps and joins
- [x] Given `icons.icon(name, "#ff0000")`, then every visible pixel is that red (tinting still works); an unknown name still gives an empty icon
- [x] Given `MAIN_TOOLBAR`, when the window opens, then no two actions share an icon (Repeat → `repeat`, Record → `record`, Duplicate → `duplicate`, Replace → `replace`, Auto-fit → `auto-fit`), and `test_every_toolbar_button_has_an_icon` still passes
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; `icons.py` and `tool_icons.py` each under 300 lines

## Files to read
- CLAUDE.md, docs/adr/0003-ui-design-system.md
- docs/UI_SPEC.md (§5 only); docs/design/ui-revamp-mockup.html (the `<symbol>` block shows each glyph on a 20 px grid)
- src/snapdoc/gui/icons.py
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` only)
- tests/test_gui.py (`test_every_toolbar_button_has_an_icon` only)

## Files to change
- src/snapdoc/gui/icons.py (constants `STROKE`, `PAD`; redraw existing glyphs to the grid; add the command glyphs; look up both tables)
- src/snapdoc/gui/tool_icons.py (new: the ten mark-up tool glyphs, same `Draw` signature)
- src/snapdoc/gui/main_window.py (`icon=` values in `MAIN_TOOLBAR` only)
- tests/test_icons.py (new)

## Steps
1. Design each glyph on a 20 × 20 grid with a 2 px margin (UI_SPEC §5; the mockup's SVG symbols are a guide), then
   multiply coordinates by 3.2 for the 64 px canvas. A helper `g(x, y)` that does the scaling keeps the code readable.
2. Outline ("regular") style only; a small filled dot is fine where the glyph needs it (record, more).
3. `tool_icons.py` exports `DRAWERS`; `icons.icon()` checks `icons._DRAWERS` then `tool_icons.DRAWERS`. No other API change.
4. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_icons.py`: `test_all_names_render`, `test_icons_are_distinct`, `test_icons_stay_inside_padding`,
  `test_icon_is_tinted`, `test_unknown_name_is_empty`, `test_toolbar_icons_are_unique` (opens the main window).

## Ready-to-paste prompt
```
Do card 41 (docs/tasks/41-icon-refresh.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/41-icon-refresh.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: refreshed icon set with mark-up tool glyphs (card 41)".
```
