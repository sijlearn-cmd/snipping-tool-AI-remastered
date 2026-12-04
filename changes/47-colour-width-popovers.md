## Changelog
- **Colour and width pop-overs:** the long swatch strip is now one colour chip and one width button. The chip opens a pop-over with only the active tool's colours (24 px round swatches, recent colours, "Custom colour…" and a hex field); the width button is a menu of Thin, Medium, Thick, Extra thick and Custom. They hide for tools that do not use them.

## Learning
Popups and custom painting (card 47)
A Qt popup (`Qt.Popup`) closes itself on an outside click or Esc, so a small pick-a-colour panel needs no extra code. When QSS cannot draw a shape (a ring with a gap around a round swatch), a widget can paint itself in `paintEvent` using the theme's colour tokens.

## Doc lines for card 50
- USER_GUIDE: "Click the colour circle to pick a colour for the tool you are using; type a hex code like 1E88E5 and press Enter for an exact colour. The width button sets line thickness."
- ARCHITECTURE / CLAUDE.md: colour bar = `gui/colour_bar.py` (chip, width menu, `set_tool`) + `gui/colour_popover.py` (pop-over, `Swatch`); `MarkupBar` calls `colour_bar.set_tool(tool_id)`.
