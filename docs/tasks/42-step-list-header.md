# 42 · Step list header and a fuller right-click menu

**Why:** Up, Down, Delete, Duplicate, Replace and Auto-fit sit in the top toolbar, far from the step list
they act on (Fitts's law, UI_SPEC §3 A3). Card 43 removes them from the top bar, so they need a new home first.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 40, 41  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want the step commands right above the step list, so that I act on a step
where I'm already looking.

Design: [UI_SPEC §4 "Step list header"](../UI_SPEC.md#step-list-header-new); picture: [mockup](../design/ui-revamp-light.png) (left panel).

## Acceptance criteria
- [x] Given the step list, then a header shows "Steps · N" (`body_strong` role) that updates as steps are added and removed, plus 28 × 28 px icon buttons Duplicate, Replace image, Move up, Move down, Delete and ⋯ (menu: "Auto-fit all…"), each with a tooltip; Delete's tooltip mentions the Del key
- [x] Given a selected step, when each header button is used, then the same action runs as today's toolbar button (duplicate, replace image, move up, move down, delete, auto-fit)
- [x] Given no step selected, then Duplicate, Replace image, Move up, Move down and Delete are disabled; given no steps at all, Auto-fit is disabled too
- [x] Given a right-click on a step, then the menu reads: Copy image, Copy caption, ─, Duplicate, Replace image…, Move up, Move down, ─, Delete, and each item works
- [x] Given thumbnails with a status, then the dot colours come from `theme.current_tokens()` (`success`, `danger`, `warning`), `STATUS_COLOURS` is gone, and the "(drag to reorder)" hint is the header's tooltip (no inline `#888`)
- [x] Given the header buttons, then their focus policy is `Qt.TabFocus`
- [x] Given the existing toolbar buttons (still there until card 43), then they still work
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§4 "Step list header" only)
- src/snapdoc/gui/step_list.py
- src/snapdoc/gui/main_window.py (`_handlers` and `_build_body` only)
- src/snapdoc/gui/step_flow.py (`duplicate_selected`, `replace_selected_image`, `auto_fit`, `move_selected`, `connect` only)
- src/snapdoc/gui/theme.py (`set_role`, `current_tokens` only), src/snapdoc/gui/icons.py (`icon`, `NAMES` only)

## Files to change
- src/snapdoc/gui/step_list.py (header, new signals `duplicateRequested`, `replaceRequested`, `moveRequested(int)`, `autoFitRequested`, menu items)
- src/snapdoc/gui/main_window.py (connect the four signals to `step_flow`; wiring only)
- tests/test_step_list.py (new)

## Steps
1. Signals in `StepListPanel`, connected in `main_window.py` next to the existing ones; no logic in `main_window.py`.
2. Icons: `duplicate`, `replace`, `up`, `down`, `delete`, `more`, tinted with `current_tokens()["text"]`.
3. Enable/disable the buttons from the list's selection (`itemSelectionChanged`) and from `set_steps`.
4. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_step_list.py`: `test_header_counts_steps`, `test_header_buttons_emit_signals` (one per button),
  `test_buttons_disabled_without_selection`, `test_context_menu_items`, `test_status_dots_use_theme_tokens`,
  `test_header_moves_step_in_window` (end to end with the `window` fixture: Move down changes the order and autosaves).

## Ready-to-paste prompt
```
Do card 42 (docs/tasks/42-step-list-header.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/42-step-list-header.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: step list header with step commands (card 42)".
```
