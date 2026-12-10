# 0003. UI design system: Fluent 2 tokens, drawn icons, grouped command bar

- Status: proposed            (proposed → accepted when the owner merges; later "superseded by NNNN")
- Date: 2026-12-04
- Decided by: owner, with the BA agent (grooming of the "UI revamp" epic, cards 40-50)
- Full spec and sources: [docs/UI_SPEC.md](../UI_SPEC.md)

## Context
The revamp touches every panel, and up to 11 cards will change the GUI, some in parallel. Without
shared rules, each card would pick its own colours, sizes and icon style, and the result would look
patched together. Four questions need one answer up front:

1. **Which design language?** Options: (a) keep our own look and polish it; (b) Microsoft Fluent 2,
   the Windows 11 design system; (c) Google Material 3. The owner and the testers run SnapDoc on Windows,
   next to Snipping Tool and Snagit. Material looks foreign there; our own look has no published
   values to check against.
2. **Where do colours, sizes and fonts live?** Today `gui/theme.py` holds 6 colours, and 8 other files
   hard-code hex colours (`preview.py`, `colour_bar.py`, `step_list.py`, …), which is why the preview
   stays light grey in the dark theme.
3. **Icons: draw them or bundle an icon set?** (a) Keep drawing them with QPainter (today: no files,
   tinted from the theme, tested); (b) bundle Fluent UI System Icons (MIT licence) as SVG files.
   (b) looks more polished out of the box, but adds data files to the Windows build (PyInstaller
   `collect_data_files`, a CLAUDE.md gotcha), the QtSvg module and a licence notice.
4. **Which commands are always visible?** 24 buttons don't fit; something has to move.

## Decision
- **Fluent 2 (b).** Colour, radius, spacing and type values are copied from Microsoft's
  `@fluentui/tokens` package (read 2026-12-04) and listed, with their source names, in UI_SPEC §6.
  The brand blue becomes Fluent's `#0f6cbd` family.
- **Design tokens live only in `gui/theme.py`**: colour dicts (`LIGHT`, `DARK`) plus `RADIUS`, `SPACING`
  and `TYPE_SCALE`. Existing token names keep their meaning. Text roles (`caption`, `body_strong`,
  `subtitle`) are set with `theme.set_role(widget, role)` and one QSS rule each. A test fails if a
  `#rrggbb` literal appears in `gui/` outside `theme.py` (allow-list: the crop frame's black/white dashes,
  which must contrast with the *screenshot*, not the theme).
- **Contrast is tested**: a Qt-free `colours.contrast_ratio()` checks every text/background pair the
  spec names (≥ 4.5 : 1 text, ≥ 3 : 1 icons and borders, WCAG 2.2 AA).
- **Icons stay drawn (a)**, redrawn to Fluent "regular" style rules (20 px grid, 1.5 px stroke, 2 px
  padding, round caps) and never reused for a different command. Mark-up tool glyphs go in a new
  `gui/tool_icons.py` so `icons.py` stays one job (command icons) and under 300 lines.
- **Command bar**: capture + import on the left, Export (one accent split button, last-used format)
  and ⋯ (New, Open, Theme) on the right. Step commands move to a header on the step list; Watermark stays
  only in the settings panel; delay and screen move into a capture-options drop-down.
- **Mark-up**: one row of icon tools with Greenshot-style letter keys, active only while the editor
  panel has focus and no text field is focused (WCAG SC 2.1.4); colour and width become two pop-over
  buttons whose options follow the active tool. The mark palettes stay as they are (a colour-blind
  simulation showed no real gain from swapping them; UI_SPEC §8).

## Consequences
- Good: one place to change the look; light and dark can't drift apart; contrast can't silently regress;
  the toolbar fits a 1024 px window; testers coming from Greenshot or Figma already know the tool keys.
- Bad: body text grows from Qt's default 9 pt (12 px) to 14 px, so panels feel larger; a few tests that
  look up `window.actions["theme"]`, `["watermark"]`, `["duplicate"]`, `["auto_fit"]` or `["replace_image"]`
  must move with their buttons (named in each card).
- Neutral: the drawn icons will never be as refined as a professional set. If the owner's hands-on test
  says they look weak, a later ADR can switch to bundled Fluent SVGs; the `icons.icon(name, colour)` API
  stays the same, so only `icons.py` / `tool_icons.py` would change.
- Not now: following the Windows accent colour, Mica backgrounds (added by card 89), a customisable toolbar, Quick Styles
  (UI_SPEC §9).
