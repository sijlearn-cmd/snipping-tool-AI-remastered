## Changelog
- **Repeat last region:** after a region capture, Shift+F10 (or the Repeat button) captures the same screen area again with no overlay. It is remembered between runs and the button stays disabled until a region exists.

## Learning
Remembering a setting (card 13)
QSettings stores small values on disk, so the app can reuse the last region after a restart. We save the rectangle as text ("x,y,w,h") and turn it back into numbers when needed, ignoring anything that looks wrong.
