## Changelog
- **Text recognition download prompt:** "Find sensitive data" now offers the one-time text-recognition download (size, source host, screenshots stay on your PC) with a progress bar, instead of just saying it isn't installed.

## Learning
Work off the UI thread (card 69)
A download can take minutes, so it runs in a QRunnable on the thread pool and reports progress through Qt signals; the window never freezes and the worker never touches a widget.
