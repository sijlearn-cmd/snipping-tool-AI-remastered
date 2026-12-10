## Changelog
- **Windows system hotkeys (module only):** new `snapdoc.hotkey_win` asks Windows to hold SnapDoc's capture keys, reports a key another app already owns with a plain message, and does nothing on other systems. It is not wired into the app yet.

## Learning
Letting the operating system hold a key (card 76)
`RegisterHotKey` tells Windows "this key combination is mine". Windows then sends only SnapDoc the key press, so the app being tested never sees it, and if another app already owns the key, Windows says so (error 1409). The calls live on one small thread with its own message loop, and tests swap in a fake `user32` object so this runs on any system.
