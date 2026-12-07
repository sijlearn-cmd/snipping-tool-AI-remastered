## Changelog
- **Export size feedback:** after an export the status bar shows the file name, size and image quality (e.g. `Exported report.pdf, 2.4 MB (Standard)`). Files over 20 MB show a small notice with a `Re-export at Standard` button instead of a pop-up.

## Learning
Non-blocking notices (card 61)
A modal dialog stops everything until it is closed. A small widget in the status bar tells the user the same thing without blocking, and it can hold a button for the fix. It is also easy to test: find the widget and click its button.
