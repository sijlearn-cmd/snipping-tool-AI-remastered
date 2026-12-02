# 04 · Spacing, rounded panels, collapsible settings, friendly empty state

**Why:** Makes the app feel finished and tells a new user what to do first.

**Status:** done  ·  **Size:** S  ·  **Depends on:** card 02  ·  **Roadmap item:** Modern UI

## Files to read
- CLAUDE.md
- src/snapdoc/gui/settings_panel.py — `__init__`
- src/snapdoc/gui/preview.py — `paintEvent`
- src/snapdoc/gui/theme.py

## Files to change
- src/snapdoc/gui/settings_panel.py (collapse button)
- src/snapdoc/gui/preview.py (empty state)
- src/snapdoc/gui/theme.py (panel padding, 8 px radius, borders)

## Steps
1. Settings panel: a chevron button in the header collapses it to a thin strip; the state is saved in QSettings.
2. Theme QSS: 12 px panel padding, 8 px corner radius, subtle borders, 8 px spacing.
3. Preview with no step: a large camera icon, then "Press F9 to capture the full screen, F10 for a region", then "or Import Images…".

## Acceptance criteria
- [x] Settings collapse/expand and the state is remembered
- [x] Empty state shows with zero steps and disappears after the first capture
- [x] No change to saved settings or exports
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_gui.py`: SettingsPanel collapses and expands; the preview reports empty state when no pixmap is set.

## Ready-to-paste prompt
```
Work on docs/tasks/04-layout-empty-state.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, write your notes to changes/04-layout-empty-state.md (not CHANGELOG.md, LEARNING.md or the board), and open a PR.
```
