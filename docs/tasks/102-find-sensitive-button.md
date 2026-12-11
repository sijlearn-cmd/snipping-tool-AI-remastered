# 102 · "Find sensitive data" button on the mark-up row

role: frontend
depends: 94, 104
size: S

**Story:** As a tester, I want a visible Find sensitive data button next to Redact, so that I can check a screenshot for emails, card numbers and keys in one click instead of hunting in the ⋯ menu.
**Role:** frontend · **Size:** S · **Depends on:** 94 (so the button never leads to the broken setup loop) · **Roadmap item:** Round 11: owner feedback (point 6)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §6. The toolbar matches UI_SPEC, but both sensitive-data commands live only in the mark-up row's ⋯ menu (`redaction_flow.py` adds them there). Key features shouldn't hide in an overflow menu **[Best practice: NN/g]**.

**How (our own choice; the developer may change details, not the criteria):**
- A 32 px icon button with a shield glyph (new drawer in `tool_icons.py`, theme-tinted) right after Redact, in the same group. Tooltip: "Find sensitive data (Ctrl+Shift+D): look for emails, phone and card numbers, keys". Click = this step; its small ▾ menu = "On this step" / "On all steps". The ⋯ menu keeps both items too.
- It is a command, not a tool: it doesn't stay pressed and doesn't change the active tool. Disabled while a search runs and when no step is selected.
- Shortcut Ctrl+Shift+D (not a single letter: it starts a slow job). Check it doesn't clash with existing shortcuts (`hotkeys` table / test).

## Acceptance criteria
- [x] Given a selected step, then a shield button sits right after Redact with the tooltip above; clicking it starts the same search as the ⋯ item.
- [x] Given its ▾ menu, when the tester picks "On all steps", then the all-steps search starts.
- [x] Given a search running or no step selected, then the button is disabled.
- [x] Given Ctrl+Shift+D with focus in the editor, then the search starts; with focus in the caption box, then also (it's a modifier shortcut, not a letter key).
- [x] Error case: given text recognition isn't installed, then the button opens the card-94 setup dialog (not a silent status message).
- [x] UI_SPEC §7 diagram shows the button. ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/markup_bar.py (`TOOL_GROUPS`, `__init__`, the ⋯ menu)
- src/snapdoc/gui/redaction_flow.py (`__init__`, `find`, `find_all`, `_buttons`)
- src/snapdoc/gui/tool_icons.py (`DRAWERS` only)

## Files to change
- src/snapdoc/gui/markup_bar.py
- src/snapdoc/gui/redaction_flow.py
- src/snapdoc/gui/tool_icons.py
- tests/test_redaction_flow.py (+ docs/UI_SPEC.md §7, one line)

## Tests to add
- `tests/test_redaction_flow.py`: `test_shield_button_starts_find`, `test_menu_all_steps`, `test_button_disabled_while_searching`, `test_shortcut_ctrl_shift_d`, `test_missing_ocr_opens_setup`.

## Ready-to-paste prompt
```
Do card 102 (docs/tasks/102-find-sensitive-button.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/102-find-sensitive-button.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Find sensitive data button on the mark-up row (card 102)".
```
