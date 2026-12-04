## Changelog
- **Export split button:** one accent "Export Word" button replaces the five format buttons. Click it to export in your last used format; the arrow lists Word, PDF, HTML, Markdown and JSON, and the one you export with becomes the new default (remembered between runs).

## Learning
Split buttons and remembered choices (card 44)
A split button has a main part that runs the usual action and an arrow that opens a menu of alternatives. The app saves the last format in QSettings (`export/last_format`) only after a file was really written, so a cancelled dialog never changes your default. An unknown saved value falls back to Word.

## Docs for card 50 to add
- USER_GUIDE.md: "Export" is one button; click for your last format, use the arrow for Word, PDF, HTML, Markdown or JSON.
- ARCHITECTURE.md / CLAUDE.md: `ActionSpec` has `split` (MenuButtonPopup) and `accent` (property `accent="true"`, styled in `MainWindow._style_export_button`); `export_flow.last_format` / `remember_format` use QSettings `export/last_format`. Card 50 may move the accent QSS into `gui/theme.py`.
