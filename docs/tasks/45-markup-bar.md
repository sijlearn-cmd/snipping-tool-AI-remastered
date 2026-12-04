# 45 · Mark-up bar: icon tools, letter keys, one grouped row

**Why:** The mark-up tools are 10 text buttons with no icons and no keyboard shortcuts, plus a second row of
swatches (UI_SPEC §3 A4). Greenshot and Figma testers expect a key per tool. `step_editor.py` is also over
the 300-line guideline (320), so the bar moves into a file of its own.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** M  ·  **Depends on:** 40, 41  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want icon tools with one-letter shortcuts, so that I can mark up a screenshot
quickly without hunting for buttons.

Design: [UI_SPEC §7](../UI_SPEC.md#7-spec-d-mark-up-tools); picture: [mockup](../design/ui-revamp-light.png) (row above the preview).

## Acceptance criteria
- [x] Given the editor, then one row shows: Select │ Box, Ellipse, Line, Arrow │ Highlight, Badge, Text │ Redact, Crop │ the colour bar … Undo, Redo, ⋯ — tools as icon-only, checkable 32 × 32 px `QToolButton`s with `Qt.TabFocus`, and tooltips like "Box (R): drag to draw a box"
- [x] Given focus in the preview (or any non-text widget in the editor), when a tool's key from UI_SPEC §7 is pressed (V, R, E, L, A, H, N, T, O, C), then that tool becomes active and its button is checked
- [x] Given a tool is active, when its key is pressed again or Esc is pressed, then no tool is active and a left-drag pans the preview (as today)
- [x] Given the Select tool with a mark selected, when Esc is pressed, then only the mark is deselected (today's behaviour in `preview.py`) and Select stays active; a second Esc puts the tool down
- [x] Given focus in the caption, the expected/actual fields or the text-label pop-up, when "rectangle" is typed, then the field gets the letters and the active tool doesn't change
- [x] Given ⋯, then its menu has "Clear marks" and "Reset crop", which work as today (Reset crop disabled when there is no crop)
- [x] Given Undo and Redo, then they are icon buttons (`undo`, `redo`) and Ctrl+Z, Ctrl+Y and Ctrl+Shift+Z still work
- [x] Given `markup_bar.TOOL_KEYS`, then every tool id from `default_tools()` has exactly one key and one icon name, keys are unique, and each icon exists
- [x] Given the Pass / Fail / Blocked buttons, then they read "✓ Pass", "✕ Fail", "– Blocked" and carry the property `status` (card 40's style colours them); the info line under them uses the `caption` role (no inline `#777`)
- [x] Given `editor.tool_buttons`, `editor.colour_bar`, `editor.clear_btn` and `editor.reset_crop_btn`, then they still exist (tests use them; the last two are now `QAction`s)
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; `step_editor.py` under 300 lines

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§7 only)
- src/snapdoc/gui/step_editor.py
- src/snapdoc/gui/tools.py (`default_tools` and the tool ids only)
- src/snapdoc/gui/preview.py (`keyPressEvent` only: what Esc does today)
- src/snapdoc/gui/theme.py (`set_role` only), src/snapdoc/gui/icons.py (`icon` only)
- tests/test_gui_tools.py (lines using `clear_btn` and `reset_crop_btn` only)

## Files to change
- src/snapdoc/gui/markup_bar.py (new: `MarkupBar` widget, `TOOL_KEYS`, key handling, ⋯ menu)
- src/snapdoc/gui/step_editor.py (use `MarkupBar`; status labels and properties; info line role)
- tests/test_markup_bar.py (new)
- tests/test_gui_tools.py (`clear_btn.click()` → `clear_btn.trigger()`, same for `reset_crop_btn`; nothing else)

## Steps
1. `TOOL_KEYS = {"select": ("V", "select"), "box": ("R", "box"), …}` in `markup_bar.py`: data, so the tooltip, the
   shortcut and the test all read one table.
2. Letter keys: one `QShortcut` per key with `Qt.WidgetWithChildrenShortcut` on the editor, and a check that
   `QApplication.focusWidget()` is not a `QLineEdit`/`QTextEdit` before switching. This meets WCAG SC 2.1.4 ("active only on focus").
   Esc is special: a `QShortcut` would fire before `Preview.keyPressEvent` and break "Esc deselects the mark", so
   let the preview handle Esc first and only put the tool down when nothing was selected.
3. `MarkupBar` emits `toolChanged(object)`; `StepEditor` keeps `_select_tool` logic and the signals it already has.
4. Leave the colour bar as it is (card 47 replaces it); just place it in the row.
5. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_markup_bar.py`: `test_row_order_and_groups`, `test_tool_keys_table_is_complete_and_unique`,
  `test_key_selects_tool` (parametrised over all ten), `test_same_key_or_escape_puts_tool_down`,
  `test_keys_ignored_while_typing_caption`, `test_more_menu_clear_and_reset_crop`, `test_undo_redo_buttons_and_shortcuts`,
  `test_status_buttons_have_glyph_and_property`.

## Ready-to-paste prompt
```
Do card 45 (docs/tasks/45-markup-bar.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/45-markup-bar.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: mark-up bar with icon tools and letter keys (card 45)".
```
