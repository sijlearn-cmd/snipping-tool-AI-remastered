## Changelog
- **Window keeps its place:** SnapDoc now returns to the same position, size and state (normal, maximized or snapped) after every capture, including cancelled and failed ones.

## Learning
Save and restore window state (card 53)
Hiding a window and calling `showNormal()` resets a maximized or snapped window. Saving `saveGeometry()` and `windowState()` before hiding, then restoring both and calling `show()`, puts it back exactly, and Qt also pulls it back on-screen if a monitor was unplugged.
