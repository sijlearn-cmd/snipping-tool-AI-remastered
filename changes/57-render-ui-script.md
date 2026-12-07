## Changelog
- **UI render script:** `python scripts/render_ui.py out/` saves pictures of the real window (main, settings collapsed, colour pop-over) in light and dark, so UI pull requests can be compared with the mockup.

## Learning
Rendering the window offscreen (card 57)
Qt can draw a window into an image without showing it on screen (`QWidget.grab()`), so a script can take "screenshots" of the app on a server and a person can check the look before merging.
