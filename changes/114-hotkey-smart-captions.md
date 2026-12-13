## Changelog
- **Hotkey captures are captioned from the focused control:** press the capture key right after opening a drop-down and the caption reads `Open the “Size” drop-down`. The page title is no longer used. Captures started from SnapDoc's own buttons, and captures where no control is found, get an empty caption.

## Learning
Read the world before you change it (card 114)
`CaptureFlow` reads the focused control the moment SnapDoc has hidden itself and before the overlay opens. After that, focus belongs to SnapDoc. The `captured` signal now carries the control (`ElementInfo | None`) instead of a string, so the receiver decides the caption and the saved caption source.

## Notes for the reviewer
- `tests/test_quick_card.py` also emitted `captured` with a title string, so its helper now passes an element. This is a one-line change outside the card's file list, and it was needed.
- A shortcut pressed while SnapDoc has focus counts as "from the button": no focus read, empty caption.
- Windows UI Automation was not run here (Linux container); tests fake `focused_element`.
