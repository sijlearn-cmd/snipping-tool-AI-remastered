## Changelog
- **Find sensitive data:** the mark-up row's ⋯ menu can now look for emails, phone numbers, card numbers and secrets on the current step, outline each one, and black them out in one click (**Redact selected**). Text recognition runs on this PC only, and the found text is never saved.

## Learning
Work off the UI thread (card 68)
Text recognition can take seconds. A `QRunnable` on `QThreadPool` does the slow work and sends its result back through a Qt signal, which Qt delivers on the UI thread. The worker never touches a widget, so the window keeps responding. A token number lets the flow ignore an answer that arrives after the tester moved to another step.
