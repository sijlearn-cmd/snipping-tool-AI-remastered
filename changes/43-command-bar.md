## Changelog
- **Grouped command bar:** the toolbar now reads Region, Full screen, Window, Repeat, Record, capture options | Import, then the export buttons and a ⋯ menu at the right edge, with text beside 20 px icons. It fits at 1024 px wide. Capture options (delay and screen) sit in one drop-down whose label reads "No delay" or "Delay N s"; ⋯ holds New session, Open session and Theme (Light / Dark / System). Up, Down, Delete, Duplicate, Replace, Auto-fit, Watermark and Theme buttons left the bar (the step list header and settings panel have them). Record turns red and reads "Recording" while on.

## Learning
Toolbar as data with groups (card 43)
An `ActionSpec` says which `group` a button is in; a separator appears where the group changes, `align_right` adds a stretchy spacer, and `menu` turns a button into a drop-down of other spec ids. Radio items (only one checked) come from a `QActionGroup`.

## Notes for the docs card (50)
- USER_GUIDE: new toolbar layout; theme is under ⋯ > Theme; watermark only in the settings panel.
- ARCHITECTURE recipe "Add a toolbar button": give the spec a `group` (not `separator_before`); put rare commands in a `menu`.
- CLAUDE.md: `ActionSpec` fields `group`, `align_right`, `text_beside`, `menu`; the recording look is a widget style sheet in `main_window._style_record_button` (could become a `QToolButton[recording="true"]` rule in theme.py).
- Deviations: touched tests/test_icons.py (it asserted removed buttons' icons); main_window.py is 333 lines (guideline 300), a split candidate for card 44.
