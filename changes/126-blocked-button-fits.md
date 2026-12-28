## Changelog
- **Blocked button stays on screen:** in a small window or a narrow step list, the Pass, Fail and Blocked buttons on each row get a little narrower instead of being cut off.

## Learning
Making drawn buttons fit their row (card 126)
The result buttons are painted by hand, so no Qt layout resizes them for us. One function, `row_button_rects`, works out
where they sit, and both painting and clicking use it. When the row is too narrow, it shrinks all three in proportion,
never below 24 px. Pictures: `changes/126-pictures/`.
