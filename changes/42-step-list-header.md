## Changelog
- **Step list header:** above the step list, "Steps · N" now sits next to 28 px icon buttons (Duplicate, Replace image, Move up, Move down, Delete, and a menu with Auto-fit all). The right-click menu also gained Duplicate, Replace image, Move up and Move down. Status dots on thumbnails now follow the theme colours.

## Learning
Signals keep panels dumb (card 42)
`StepListPanel` only shows steps and emits signals such as `moveRequested(-1)`; it never edits the document. `main_window.py` connects each signal to a `step_flow` method, and `Document` does the real change. That is why the same action can come from a toolbar button, a header button or a right-click menu without copying logic.

## Docs lines for card 50 (not edited here)
- USER_GUIDE.md: the step commands (duplicate, replace, move, delete, auto-fit) are above the step list and in its right-click menu.
- ARCHITECTURE.md: `StepListPanel` signals `duplicateRequested`, `replaceRequested`, `moveRequested(int)`, `autoFitRequested` are wired in `main_window._build_body`; status dot colours come from theme tokens `success`/`danger`/`warning` (`STATUS_TOKENS` in `step_list.py`).
- Note: `tests/test_gui.py::test_context_menu_has_copy_and_step_commands` was updated (outside the card's file list) because the menu gained items.
