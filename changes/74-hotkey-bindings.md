## Changelog
- **Hotkey bindings (logic only):** capture keys are now data in `snapdoc/hotkeys.py`, with three presets (F-keys, Print Screen, Ctrl+Shift+digits), a duplicate-key check and plain warnings for keys Windows or browsers already use. The GUI will use it in later cards.

## Learning
Keys as data (card 74)
Instead of writing "F10" inside the code that listens for it, we keep a table of action to key text. Presets, clash checks and saving all work on that table, so changing a key never means editing the capture code.
