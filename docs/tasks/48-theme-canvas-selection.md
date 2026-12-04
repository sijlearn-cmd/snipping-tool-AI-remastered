# 48 · Preview canvas, selection outline and region overlay follow the theme

**Why:** In the dark theme the preview canvas stays light grey (`#eef0f3`), a bright patch in a dark window
(UI_SPEC §3 A9). The selection outlines use a fixed blue that doesn't match the new accent.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 40  ·  **Roadmap item:** UI revamp

**Story:** As a tester who works in the dark theme, I want the preview area to be dark too, so that the
screenshot stands out and my eyes don't have to adjust.

Design: [UI_SPEC §6.1](../UI_SPEC.md#61-colours) (`canvas`, `border`, `accent`, `muted`) and §6.5 (`subtitle`).

## Acceptance criteria
- [ ] Given the dark theme, when the preview paints, then the background is `canvas` (`#141414`); in the light theme `#ebebeb` (test: render the widget to an image and sample a corner pixel)
- [ ] Given a screenshot in the preview, then its 1 px outline uses `border`, and the dashed outlines of a selected mark and of a drag in progress use `accent`
- [ ] Given no screenshot, then the empty-state drawing uses `muted`, its heading is 20 px semibold (`TYPE_SCALE["subtitle"]`) and its other text 14 px
- [ ] Given a region capture, then the overlay's selection rectangle uses `accent`
- [ ] Given the theme is switched while the window is open, when the preview repaints, then it uses the new colours (colours are read from `theme.current_tokens()` at paint time)
- [ ] Given `preview.py` and `region_selector.py`, then no `#rrggbb` literal is left in either
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§6.1 and §6.5 only)
- src/snapdoc/gui/preview.py (`paintEvent`, `_paint_empty_state` and the outline drawing only: `grep -n "QColor" src/snapdoc/gui/preview.py`)
- src/snapdoc/gui/region_selector.py (`paintEvent` only)
- src/snapdoc/gui/theme.py (`current_tokens`, `TYPE_SCALE` only)

## Files to change
- src/snapdoc/gui/preview.py
- src/snapdoc/gui/region_selector.py
- tests/test_preview.py (new)
- tests/test_region_selector.py (one test for the overlay colour)

## Steps
1. Read `theme.current_tokens()` once per `paintEvent`; don't cache it on the widget (the theme can change).
2. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_preview.py`: `test_canvas_colour_follows_theme` (parametrised light/dark), `test_selection_outline_uses_accent`,
  `test_empty_state_uses_muted_and_subtitle_size`, `test_repaint_after_theme_switch`.
- `tests/test_region_selector.py`: `test_selection_rectangle_uses_accent`.

## Ready-to-paste prompt
```
Do card 48 (docs/tasks/48-theme-canvas-selection.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/48-theme-canvas-selection.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: preview canvas and selection colours follow the theme (card 48)".
```
