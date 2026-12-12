## Changelog
- **One New capture button:** the capture modes (Region, Window, Full screen, Repeat last region) and the delay and screen options now sit in one New capture menu. Clicking the button repeats the last mode you used. The bar is shorter, so labels are no longer cut off at 1280 px. Export now reads "Export report" and Record reads "Record clicks".

## Learning
Progressive disclosure (card 106)
Show the common action up front and tuck the rare ones one click away. Here a split button runs the last-used mode and its menu holds the others; the last choice is remembered in QSettings (`capture/last_mode`), and a saved value we don't know falls back to Region.
