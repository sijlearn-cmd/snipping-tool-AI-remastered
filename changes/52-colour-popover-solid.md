## Changelog
- **Colour picker readable again:** the colour pop-over now sits on a solid panel in light and dark themes, so "Custom colour…" and the hex field no longer disappear over a busy screenshot.

## Learning
Translucent windows (card 52)
A window with `WA_TranslucentBackground` only shows what you paint yourself, so a style-sheet background was never drawn and the screenshot showed through. We dropped translucency and round the corners with `setMask`, so every visible pixel is the opaque `panel` colour. The corners are 8 px round (`RADIUS["overlay"]`), but the mask edge is not anti-aliased, a small trade for guaranteed opacity.
