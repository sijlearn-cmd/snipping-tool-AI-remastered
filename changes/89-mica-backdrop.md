## Changelog
- **Mica backdrop:** on Windows 11 (build 22621+) the window and toolbar use the soft Mica background; other systems look the same as before.

## Learning
Asking the OS for a look (card 89)
Windows' compositor (DWM) can draw a window's background. We ask it through one API call; if it refuses, we change nothing, so the app never ends up half-styled.
