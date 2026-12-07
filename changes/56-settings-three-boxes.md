## Changelog
- **Report settings in three boxes:** the settings panel now groups its fields into Report, Layout and Watermark boxes with labels above the fields, a compact Logo row, and a scroll bar when the window is short (the title and hide button stay put).

## Learning
Scroll areas and size hints (card 56)
A `QScrollArea` shows a taller widget through a small window and adds a scroll bar. Qt layouts also ask each widget for its minimum size; a long check box text can force a pane wider than the splitter allows, so such widgets use the `Ignored` size policy and the scroll area gets its own minimum width.
