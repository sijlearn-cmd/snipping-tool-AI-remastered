## Changelog
- **Settings panel button:** "Report settings" and one collapse/expand button now share a header row. When the panel is folded the button stays visible at the top of the strip, so the settings can always be reopened. A checkable "Report settings" item in the ⋯ More menu does the same, and the side panels can no longer be dragged to 0 px.

## Learning
Why a button can be 0 px wide (card 51)
A style sheet's padding is taken from a widget's size. The theme gave the group box 12 px of padding on each side, which left no room in a 40 px strip, so Qt squeezed the button to 0 px. Fix: drop the padding while folded and give the button a fixed size.

## User Guide line (for the manager to fold)
Report settings: click the › button at the top right of the panel to hide it; click ‹ on the thin strip to bring it back. ⋯ More > Report settings does the same.
