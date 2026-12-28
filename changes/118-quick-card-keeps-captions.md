## Changelog
- **Quick card keeps your caption:** text typed on the card is now saved when the next capture or a recording starts, when the card times out and when you quit SnapDoc. A card you didn't type in no longer overwrites a caption typed in the main window.

## Learning
Typed by a person or set by the program (card 118)
Qt's `textEdited` signal fires only when a person changes a text box; `setText` in code does not trigger it. The card uses it to know whether it has anything new to save. A small window can also watch another window's events (an "event filter"), here to save its text when the main window closes.
