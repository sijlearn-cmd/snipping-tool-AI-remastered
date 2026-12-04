# 47 · Colour and width pop-overs that follow the tool

**Why:** Today's colour bar shows up to 21 swatches of 20 px in one long row, with two palettes side by side,
so testers must know which applies to which tool. The selected ring is invisible in the dark theme
(1.15 : 1), swatches are below WCAG's 24 px minimum, and tooltips show hex codes (UI_SPEC §3 A5, A6, A11).

**Status:** todo  ·  **Role:** frontend  ·  **Size:** M  ·  **Depends on:** 45, 46  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want one colour button that shows only the colours my current tool uses, so
that I pick the right colour in two clicks.

Design: [UI_SPEC §8](../UI_SPEC.md#8-spec-e-colour-and-width-picker); picture: [mockup](../design/ui-revamp-light.png) (open pop-over).

## Acceptance criteria
- [x] Given the mark-up bar, then the swatch strip is gone; a colour chip button (a 20 px circle in the current colour, ▾) and a width button (line icon, ▾) sit after the tools
- [x] Given the chip is clicked, then a pop-over (8 px corners) shows "Colour" with the active tool's palette as 24 px round swatches, 5 per row, 8 px apart; "Recent" with up to 8 colours (hidden when empty); "Custom colour…" and a hex field
- [x] Given a swatch is clicked, then the colour is used (the highlight colour when the tool is Highlight), recent colours update as today, and the pop-over closes; with a mark selected, the mark is restyled (existing `colourPicked` / `highlightPicked` signals)
- [x] Given "#1e88e5" or "1E88E5" typed in the hex field and Enter, then that colour is used; invalid text gets a `danger` border and changes nothing
- [x] Given "Custom colour…", then `QColorDialog` opens on the current colour (it has Qt's built-in "Pick Screen Color"), and OK uses the picked colour
- [x] Given Highlight is the active tool, then the pop-over shows the 4 highlight colours and the width button is hidden; given Select with nothing selected, Redact or Crop, then the chip and the width button are hidden; given Box, Ellipse, Line or Arrow, both show; Badge and Text show only the chip (all from `colours.palette_for` / `uses_width`)
- [x] Given a selected mark, then the chip shows that mark's colour and the width button its width (today's `show_selection`)
- [x] Given every swatch, then its tooltip and accessible name are the colour's name (`colours.colour_name`); the selected swatch has a 2 px ring in `text` with a 2 px `panel` gap, visible on white and black swatches in both themes
- [x] Given keyboard use, then Tab reaches the swatches, arrow keys move between them, Enter or Space picks, and Esc closes the pop-over with no change
- [x] Given the width button, then its menu lists Thin 2 px, Medium 4 px, Thick 6 px, Extra thick 10 px (each drawn as a line) and "Custom…" (1-20 px); the current width is checked
- [x] Given a restart, then recent colours are still there (QSettings `marks/recent_colours`, unchanged), and the existing colour tests in `tests/test_gui.py` and `tests/test_gui_tools.py` pass unchanged (keep the attribute names `colour_buttons`, `highlight_buttons`, `recent_buttons`, `more_btn`, `width_spin`)
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; no `#rrggbb` literal left in `colour_bar.py`

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§8 only)
- src/snapdoc/gui/colour_bar.py
- src/snapdoc/colours.py (`colour_name`, `palette_for`, `uses_width`, `WIDTH_PRESETS` only)
- src/snapdoc/gui/markup_bar.py (where the tool changes and the colour bar is placed only)
- src/snapdoc/gui/theme.py (`current_tokens`, `RADIUS` only)
- tests/test_gui_tools.py (`test_colour_bar_*` only), tests/test_gui.py (`test_swatch_restyles_selected_mark_and_saves`, `test_highlight_swatch_only_touches_highlights` only)

## Files to change
- src/snapdoc/gui/colour_bar.py (chip + pop-over + width menu; `set_tool(tool_id)`)
- src/snapdoc/gui/markup_bar.py (call `colour_bar.set_tool` when the tool changes; one or two lines)
- tests/test_colour_bar.py (new)

## Steps
1. The pop-over is a `QFrame` with `Qt.Popup` (closes on outside click and Esc); swatches are `QToolButton`s with an
   accessible name. The ring is drawn by QSS `:checked` with the theme's `text` and `panel` colours.
2. Swatch fill colours come from the palette data; every other colour comes from `theme.current_tokens()`.
3. If `colour_bar.py` passes 300 lines, split the pop-over into `gui/colour_popover.py` (allowed: same job, new file).
4. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_colour_bar.py`: `test_chip_opens_popover_with_tool_palette`, `test_swatch_pick_closes_and_updates_recent`,
  `test_hex_field_valid_and_invalid`, `test_custom_colour_uses_dialog` (monkeypatch `QColorDialog.getColor`),
  `test_visibility_follows_tool` (parametrised), `test_swatches_named_and_24px`, `test_keyboard_navigation_and_escape`,
  `test_width_presets_menu`.

## Ready-to-paste prompt
```
Do card 47 (docs/tasks/47-colour-width-popovers.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/47-colour-width-popovers.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: colour and width pop-overs that follow the tool (card 47)".
```
