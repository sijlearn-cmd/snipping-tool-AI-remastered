## Changelog
- **Flat buttons and thin dividers:** toolbar, mark-up, step-header and settings buttons are flat (no border at rest; hover, pressed and checked fills only), menu buttons show a chevron beside the label (none on the dots buttons), checked check boxes show a white tick, and pane and tool-group dividers are 1 px lines.

## Learning
Style sheets and QProxyStyle (card 54)
A Qt style sheet (QSS) can set colours, borders and sizes, but it cannot draw a shape such as a tick or a chevron without an image file. SnapDoc keeps no image files, so a small `QProxyStyle` (`SnapStyle` in `theme.py`) wraps Fusion and paints those two shapes with QPainter in the current theme colours. A splitter handle is made a thin line by giving it a 1 px content width and window-coloured borders on each side, which keeps a 5 px drag area.
