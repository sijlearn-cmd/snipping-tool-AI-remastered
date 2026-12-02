# Card 08 · Blur / pixelate / black-out redaction

## Changelog line
- Redact tool: hide sensitive data with pixelate, blur or black-out. Reports contain only the hidden version; the original PNG is untouched.

## Learning notes
- **Non-destructive editing:** a redaction is stored as data (`Redact(x, y, w, h, mode)`) and applied only when rendering, so the original screenshot file never changes.
- **`apply` vs `draw`:** most annotations paint on a transparent layer. Redaction must change the screenshot's own pixels, so annotations may have an optional `apply(img)` step that `draw_all` runs first.
- **Pixelate:** shrink the area to 1/12 size, then enlarge with NEAREST, which leaves big blocks. **Blur:** Gaussian blur. **Black:** solid fill.
- **Clamping:** rectangles are cut to the image bounds, so a redaction at the edge (or fully outside) can't crash.
- Unknown modes fall back to pixelate so data is never left visible by mistake.
