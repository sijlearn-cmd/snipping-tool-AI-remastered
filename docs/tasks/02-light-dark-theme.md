# 02 · Light/dark theme

**Why:** A modern, comfortable look; many testers work in dark mode all day.

**Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Modern UI

## Files to read
- CLAUDE.md
- src/snapdoc/gui/app.py
- src/snapdoc/gui/main_window.py — `MAIN_TOOLBAR` and `_handlers` only

## Files to change
- src/snapdoc/gui/theme.py (new: colour tokens + one QSS template)
- src/snapdoc/gui/app.py (apply saved theme at start)
- src/snapdoc/gui/main_window.py (Theme toggle: Light / Dark / System)

## Steps
1. `theme.py`: `LIGHT` and `DARK` dicts of colour tokens (window, panel, text, muted, accent, border); one stylesheet template filled from the dict; `apply_theme(app, name)`; 'system' follows `QGuiApplication.styleHints().colorScheme()`.
2. Replace hard-coded colours such as `color:#777` in panels with theme tokens (grep `color:` under `gui/`).
3. Save the choice in QSettings; apply it in `gui/app.py` before the window shows.
4. `gui/main_window.py` is near the 300-line limit: put new handler logic in a small `gui/*_flow.py` module (like `export_flow.py`) and keep only the `ActionSpec` + one-line mapping in main_window.

## Acceptance criteria
- [x] Switching theme applies instantly and is remembered after restart
- [x] Settings form, step list and preview text are readable in both themes
- [x] Exports are unchanged (theme is GUI-only)
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_gui.py`: `apply_theme` sets a non-empty stylesheet for light and dark; an unknown name falls back to light.

## Ready-to-paste prompt
```
Work on docs/tasks/02-light-dark-theme.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
