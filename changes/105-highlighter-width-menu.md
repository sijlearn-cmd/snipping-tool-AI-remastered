## Changelog
- **Highlighter width menu:** picking Thin/Medium/Thick on a selected highlighter stroke now gives the same thickness the pen draws (Medium = 18 px), and the menu ticks the matching preset.

## Learning
Two units for one setting (card 105)
The width menu speaks in line widths (2/4/6/10) but a highlighter stroke stores pen pixels (line width x 4.5). Convert in one place going in (`marker_width`) and the reverse going out, so the menu and the mark never disagree.
