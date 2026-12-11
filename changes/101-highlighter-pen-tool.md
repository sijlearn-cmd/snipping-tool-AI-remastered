## Changelog
- **Highlighter pen:** the Highlight tool (H) now draws freehand where you drag, like a real highlighter; hold Shift when you press to draw a straight line. The width menu works for it too (Medium = 18 px).

## Learning
Drawing live, then saving (card 101)
While you drag, the preview paints a temporary stroke with Qt (a round pen, multiplied into the picture). On release the tool turns the same points into a saved `Marker` mark, so what you see while drawing matches the export.
