## Changelog
- **Highlighter stroke mark:** a new free-form `Marker` mark follows a path like a real highlighter pen. Text under it stays dark and a stroke crossing itself is not darker. The pen tool that draws it comes in card 101; old box highlights are unchanged.

## Learning
Multiply blending (card 100)
A real highlighter tints the page instead of covering it. "Multiply" does that: each pixel is multiplied by the colour, so white becomes yellow but black stays black. The stroke is drawn once as a single mask, so overlapping parts are not counted twice. Long strokes are thinned with the Ramer-Douglas-Peucker algorithm, which drops points that lie on a nearly straight line.
