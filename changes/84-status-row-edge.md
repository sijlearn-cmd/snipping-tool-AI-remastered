## Changelog
- **Result colour on step rows:** each step in the list now has a 3 px coloured bar on its left edge (green Pass, red Fail, amber Blocked); rows with no result have none. The dot stays, and each row now has screen-reader text that names the result.

## Learning
Paint at draw time, not at build time (card 84)
The edge is drawn in the row's `paint` method and reads the theme colour then, so a theme switch shows on the next repaint with no rebuild. The colour is never the only signal: the dot and the "Result: Fail" text carry the meaning too.
