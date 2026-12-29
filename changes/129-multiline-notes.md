## Changelog
- **Multi-line results:** Expected and Actual now hold several lines, so a pasted error log keeps its line breaks in the app and in reports. The boxes start two lines high, grow to four, then scroll.

## Learning
One-line and multi-line text boxes (card 129)
In Qt, `QLineEdit` holds one line and `QPlainTextEdit` holds many. The new `NoteEdit` class builds on the
caption box (inheritance) and overrides only what differs: its height, and that Enter and paste keep line
breaks. `setTabChangesFocus(True)` makes Tab move to the next field instead of typing a tab.
