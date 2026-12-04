## Changelog
- **Mark-up bar:** the ten mark-up tools are now one row of icon buttons (Select, shapes, emphasis and labels, redact and crop) with one-letter keys (V, R, E, L, A, H, N, T, O, C); press a key again or Esc to put the tool down. Undo and Redo are icons, "Clear marks" and "Reset crop" moved into a ⋯ menu, and Pass / Fail / Blocked read "✓ Pass", "✕ Fail", "– Blocked".

## Learning
Shortcuts that only work on focus (card 45)
A single-letter shortcut is risky: typing "arrow" in a caption must not switch tools. WCAG 2.1.4 allows single-key shortcuts that are active only on focus. The bar registers `QShortcut`s on the editor panel (so they work only while focus is inside it) and also checks that the focused widget is not a text field. Esc is left to the preview first, because it deselects a mark before it puts the tool down.

## Lines for other docs (card 50 to apply)
- ARCHITECTURE.md / CLAUDE.md: the mark-up row lives in `gui/markup_bar.py` (`MarkupBar`, `TOOL_KEYS`: tool id -> key and icon name; `TOOL_GROUPS` gives the order). `editor.clear_btn` and `editor.reset_crop_btn` are now `QAction`s in the ⋯ menu (use `.trigger()`, not `.click()`); `tool_buttons` are `QToolButton`s.
- USER_GUIDE.md: tool keys V R E L A H N T O C; the same key or Esc puts the tool down (drag then pans); with Select and a mark selected, Esc only deselects.
- Gotcha: letter keys are ignored while a caption, note or text-label field has focus.
