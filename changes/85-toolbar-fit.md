## Changelog
- **Toolbar fits small windows:** when the button labels don't fit, the toolbar switches to icons (the tooltips still name each button), and the Export button keeps its label longest. Labels come back when the window is wide again.

## Learning
Event filters (card 85)
An event filter is a small object that watches another widget's events, here its resize, without changing the widget's class. The toolbar uses one to measure how wide its buttons need to be and switch between icon-and-label and icon-only.
