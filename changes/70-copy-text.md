## Changelog
- **Copy text from a step:** right-click a step and choose "Copy text" to put the text shown in the screenshot on the clipboard, one line per row of text. Redacted and cropped-away text is never copied.

## Learning
Doing slow work off the UI thread (card 70)
Reading text from an image can take seconds. If it ran on the UI thread the window would freeze, so a QRunnable does the work in a thread pool and reports back with a signal. The status bar shows "Reading text…" meanwhile.
