# 49 · No hard-coded colours outside `theme.py` (guard test)

**Why:** After cards 42, 43, 45, 47 and 48, two inline colours remain (the recording indicator and the logo
warning). A guard test stops new ones creeping back, which is how the dark-theme
preview bug happened (ADR 0003).

**Status:** done  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 42, 43, 45, 47, 48  ·  **Roadmap item:** UI revamp

**Story:** As the owner, I want a test that fails when someone hard-codes a colour in the GUI, so that
light and dark themes can't drift apart again.

Design: [ADR 0003](../adr/0003-ui-design-system.md) ("Design tokens live only in `gui/theme.py`").

## Acceptance criteria
- [x] Given every `.py` file in `src/snapdoc/gui/` except `theme.py`, when the guard scans their string literals (not docstrings or comments), then none contains a CSS colour like `#abc` or `#aabbcc`, apart from the allow-list
- [x] Given the allow-list, then it holds only `step_editor.py`'s crop-frame black and white dashes (they must contrast with the screenshot, not the theme) and `tools.py`'s `Style` defaults (mark colours are screenshot data, equal to `PALETTE[0]` / `HIGHLIGHT_PALETTE[0]`), each entry with a one-line reason
- [x] Given a file with a new hard-coded colour, when the test runs, then it fails and the message names the file and line and says "use a theme token (gui/theme.py)"
- [x] Given recording is on, then the status-bar indicator uses the `danger` role (readable in both themes: 5.9 : 1 light, 5.2 : 1 dark)
- [x] Given a logo file that can't be read, then the settings panel's warning uses the `danger` role
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/adr/0003-ui-design-system.md
- tests/test_architecture.py
- src/snapdoc/gui/recorder_flow.py (`indicator` lines only), src/snapdoc/gui/settings_panel.py (`f_logo_warning` lines only),
  src/snapdoc/gui/theme.py (`set_role` only)

## Files to change
- tests/test_architecture.py (the guard)
- src/snapdoc/gui/colour_popover.py (swatch fallback colour: `PALETTE[0]`)
- src/snapdoc/gui/recorder_flow.py
- src/snapdoc/gui/settings_panel.py

## Steps
1. Use `ast` to walk each module's string constants and skip docstrings; match `#[0-9a-fA-F]{3}` or `{6}` as a whole word
   (so CSS like `border:1px solid #888` is caught).
2. Run the guard first: any hit not listed here means an earlier card missed one; fix it if it's in a file above,
   otherwise stop and say so (don't widen the allow-list to pass).
3. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_architecture.py`: `test_no_hard_coded_colours_in_gui`, `test_colour_guard_reports_file_and_line` (feed it a
  small source string),
  `test_recording_indicator_uses_danger_role`, `test_logo_warning_uses_danger_role`.

## Ready-to-paste prompt
```
Do card 49 (docs/tasks/49-no-hardcoded-colours.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/49-no-hardcoded-colours.md (not CHANGELOG.md, not the board),
and open a PR titled "test: guard against hard-coded GUI colours (card 49)".
```
