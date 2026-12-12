## Changelog
- **Result buttons on every step row:** each row in the step list now shows its caption in up to three lines and has its own Pass, Fail and Blocked buttons. The current result is filled with its colour; click it again to clear it. With the list focused, press P, F or B to set the current step's result and 0 to clear it. If the session can't be saved, the row keeps its old result and the status bar shows the save error.

## Learning
Widgets inside list rows (card 107)
A list row can hold real widgets (`QListWidget.setItemWidget`), such as buttons. The widget gets the row's rectangle, so a delegate's `updateEditorGeometry` says where it sits. Don't mark such a widget "transparent for mouse events" to let drags through: Qt then skips its child buttons too. Leave its mouse handlers alone and clicks outside the buttons reach the list on their own.
