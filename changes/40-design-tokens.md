## Changelog
- **Design tokens:** the app theme now has 22 colour tokens (hover, pressed, disabled, focus, success, danger, warning), corner-radius, spacing and type-size tables, and the Windows 11 blue; all text pairs meet WCAG AA (4.5 : 1). Buttons get hover/pressed/checked/disabled/focus states, and the app font is Segoe UI Variable 14 px.

## Learning
Design tokens and contrast (card 40)
A design token is a named value (a colour, a corner size, a text size) kept in one place, so widgets ask for "danger" or "radius_control" instead of writing a hex code. `colours.contrast_ratio` measures how readable one colour is on another (WCAG: at least 4.5 : 1 for text), and `theme.set_role(label, "caption")` picks a text style by name.

## Docs lines for card 50 (not edited here)
- CLAUDE.md gotcha: "Colours, radii, spacing and type sizes live in `gui/theme.py` tokens (`LIGHT`/`DARK`, `RADIUS`, `SPACING`, `TYPE_SCALE`); read the live colours with `theme.current_tokens()`, set text styles with `theme.set_role`. `colours.contrast_ratio` checks WCAG contrast."
- ARCHITECTURE.md: theme recipe = add a token to both `LIGHT` and `DARK` (same keys), then use `$name` in `QSS`.
