# 52 · Colour pop-over: solid background in both themes

role: frontend
depends: —
size: S

**Story:** As a tester marking up a busy screenshot, I want the colour picker to sit on a solid panel, so that I
can see the swatches, "Recent", "Custom colour…" and the hex field clearly.
**Role:** frontend · **Size:** S · **Depends on:** — · **Type:** bug · **Roadmap item:** — (bug: screenshot shows through the colour picker)

**Why:** `colour_popover.py:83` sets `Qt.WA_TranslucentBackground` (for round corners) and the style-sheet
background is never painted: the pixel inside the top edge is `rgba(0, 0, 0, 0)`. The screenshot shows
through and "Custom colour…" is invisible. Full requirement: [UI_FIX_REQUIREMENTS.md R3](../UI_FIX_REQUIREMENTS.md#r3-the-colour-picker-has-a-solid-background);
picture: [today](../design/round7-evidence/today-dark-colour-popover.png).

## Acceptance criteria
- [ ] Given either theme, when the pop-over opens, then every pixel inside its 1 px border is the `panel` colour with alpha 255 (sample the padding area of `popover.grab()`)
- [ ] Given either theme, then the pop-over has a 1 px `border` edge and 8 px corners (`RADIUS["overlay"]`); square corners are acceptable only if round ones would need translucency again (say which in the changes note)
- [ ] Given either theme, then "Colour", "Recent" (`muted`), "Custom colour…" and the hex text (`text`) are drawn on `panel` and meet 4.5 : 1 (`colours.contrast_ratio`)
- [ ] Given the user switches theme, when the pop-over next opens, then it uses the new theme's colours
- [ ] Regression: 2 clicks to any colour, Esc closes without change, a click outside closes it, arrow keys move between swatches, Enter picks; all tests in `tests/test_colour_bar.py` still pass
- [ ] Error case: given invalid hex text and Enter, then the field gets the `danger` border and the pop-over stays opaque
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R3 only)
- src/snapdoc/gui/colour_popover.py
- src/snapdoc/gui/theme.py (`current_tokens`, `RADIUS` only)
- tests/test_colour_bar.py (the `bar` fixture and `test_chip_opens_popover_with_tool_palette` only)

## Files to change
- src/snapdoc/gui/colour_popover.py
- tests/test_colour_bar.py

## Steps
1. Write the failing pixel test first (it fails offscreen today, so no Windows machine is needed).
2. Simplest fix: drop `WA_TranslucentBackground` and let the style sheet paint. If you keep round corners, paint the
   rounded `panel` rectangle and border yourself in `paintEvent` with `QPainter` (colours from `theme.current_tokens()`), or use `setMask`.
3. No hex colours in the file (the guard test in `tests/test_architecture.py` checks).

## Tests to add
- `tests/test_colour_bar.py`: `test_popover_background_is_opaque_panel` (parametrised light/dark),
  `test_popover_text_contrast`, `test_popover_follows_theme_switch`, `test_invalid_hex_keeps_popover_opaque`.

## Ready-to-paste prompt
```
Do card 52 (docs/tasks/52-colour-popover-solid.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/52-colour-popover-solid.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: colour pop-over has a solid background (card 52)".
```
