## Changelog
- **Compact step list:** rows are about 66 px tall with 96 x 54 px thumbnails, captions stop at 2 lines ending in "…" (the full caption is the tooltip), the list has no horizontal scroll bar, and the step-header icons are re-tinted when the theme changes. The editor shows the image info on the left of the zoom row, the zoom buttons are flat, and the Expected/Actual placeholders are short.

## Learning
Painting your own list rows (card 55)
A QStyledItemDelegate lets you draw each row yourself. SnapDoc lets Qt draw the thumbnail and selection, then draws the caption itself with QTextLayout, which wraps it to two lines and elides the end with "…". Icons made once at start-up keep their old colour, so a `retint()` method redraws them when the theme changes.
