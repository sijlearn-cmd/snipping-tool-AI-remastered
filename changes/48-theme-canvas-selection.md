## Changelog
- **Preview follows the theme:** the preview canvas, screenshot outline, selection and drag outlines, empty state and region-capture rectangle now take their colours from the active theme (dark canvas in dark mode); the empty state gains a "No screenshot yet" heading.

## Learning
Reading colours at paint time (card 48)
A widget's paintEvent runs again after every update(), so reading theme.current_tokens() inside it (not in __init__) means a theme switch shows up on the next repaint with no extra wiring.
