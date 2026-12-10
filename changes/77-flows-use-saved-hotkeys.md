## Changelog
- **Capture and record use your saved keys:** the capture keys and the record key now come from the saved hotkey choice (defaults stay F9, F10, Shift+F10, F11 and F8). The status bar and the "capture a region first" and "Press … to stop" messages name the keys you actually use.

## Learning
One place for a setting (card 77)
The capture and record code used to hard-code its keys. Now both read the saved choice, so changing a key in one place changes it everywhere. If Windows refuses a new key, the old key keeps working, because the code puts the refused action back on its old key.
