# Card 03 · Icon toolbar

## Changelog line
- Toolbar buttons now show a simple icon with the text underneath; tooltips include the shortcut
  (e.g. "Capture the whole screen (F9)"). Icons re-colour when you switch theme.

## Learning notes
- **Icons drawn in code**: `gui/icons.py` paints each icon with `QPainter` (lines, boxes, polygons)
  onto a transparent 64x64 picture. No image files, no new dependency.
- **Tinting from the theme**: the icon colour is the theme's `text` token, so it is dark on the
  light theme and light on the dark theme. `retint()` redraws them after the theme button is pressed.
- **Data-driven toolbar**: a button's icon is just `ActionSpec.icon="name"`.
- `main_window.py` is at the 300-line limit, so toolbar tips were shortened and its header docstring compacted.

## Notes for the maintainer
- Added icons beyond the card's list (capture-window, html, markdown) because every button needs one.
- The watermark button has no separate tip (its text "Watermark: OFF/ON" is the tooltip) to save lines.
- `mypy --python-version 3.12` reports 9 errors that also occur on unmodified main (numpy stubs, etc.);
  none are in the changed code.
