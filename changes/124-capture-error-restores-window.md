## Changelog
- **A failed capture brings SnapDoc back:** if anything goes wrong while taking a screenshot, the window returns (also from the taskbar) with a short message, the next capture works, and the details go to the log.

## Learning
Cleaning up after any error (card 124)
The app hides its window before a screenshot, so every way out of that step has to show it again. The old code only expected our own `CaptureError`; any other error skipped the "show the window" line and left the app invisible and "busy". At a point like this it is right to catch every `Exception`: log the full details for the developer (`log.error(..., exc_info=error)`), show the tester one plain sentence, and undo what was half done (the window, the busy flag, any overlay already on screen). Keep the `try` block small: handing the finished image to the rest of the app happens after it, so a bug there is not reported as a failed capture.
