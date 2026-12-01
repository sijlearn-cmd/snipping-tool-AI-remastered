# 06 · Light/dark theme and icon toolbar

**Why:** A modern, readable look; testers often work in dark mode for hours.

**Size:** M  ·  **Depends on:** card 03

## Files to read
- CLAUDE.md
- gui/main_window.py — `_build_toolbar` and `main()` only

## Files to change
- gui/theme.py (new: palettes + stylesheet)
- gui/icons.py (new: icons drawn with QPainter, or bundled SVGs in gui/icons/)
- gui/main_window.py

## Steps
1. theme.py: `LIGHT` and `DARK` colour dicts → one QSS template; `apply_theme(app, name)`; 'system' follows `QStyleHints.colorScheme()`.
2. Toolbar: icon + text-under-icon buttons, grouped: Capture (Full, Region, Delay, Screen) | Steps (Import, Up, Down, Delete) | Report (Watermark, Word, PDF) | Session (New, Open). Tooltips show shortcuts.
3. Theme menu or toggle button (Light / Dark / System), saved in QSettings.
4. Icons: simple monochrome icons that recolour with the theme (no new dependency; SVGs drawn by hand are fine).

## Acceptance criteria
- [ ] Theme switch applies instantly and is remembered after restart
- [ ] Every toolbar button has an icon and a tooltip
- [ ] Text is readable in both themes (check the settings form and list)
- [ ] `pytest -q` passes

## Tests to add
- test_theme.py: `apply_theme` sets a non-empty stylesheet for light and dark; unknown name falls back to light.

## Ready-to-paste prompt
```
Work on docs/tasks/06-theme-toolbar.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 06: Light/dark theme and icon toolbar".
```
