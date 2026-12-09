## Changelog
- **Hotkey decision (ADR 0005):** on Windows, capture hotkeys will use the system hotkey API (`RegisterHotKey`), so keys stop reaching the app under test and clashes with other apps are reported; macOS/Linux keep pynput.

## Learning
Listening vs owning a key (card 75)
A keyboard *listener* (pynput) hears every key but can't stop it reaching other apps. A *system hotkey* (Windows `RegisterHotKey`) asks the OS to own one key combo: only SnapDoc gets it, and the OS says "already taken" (error 1409) if another app owns it first.
