# 03 · Icon toolbar

**Why:** Faster to scan than a row of words; matches modern capture tools.

**Size:** S  ·  **Depends on:** card 02  ·  **Roadmap item:** Modern UI

## Files to read
- CLAUDE.md
- src/snapdoc/gui/actions.py
- src/snapdoc/gui/main_window.py — `MAIN_TOOLBAR`, `_build_toolbar`
- src/snapdoc/gui/theme.py

## Files to change
- src/snapdoc/gui/icons.py (new: simple monochrome icons drawn with QPainter, tinted from the theme)
- src/snapdoc/gui/actions.py (`ActionSpec.icon: str = ""`)
- src/snapdoc/gui/main_window.py (an icon id per ActionSpec; text under icon)

## Steps
1. `icons.py`: `icon(name, color) -> QIcon` for capture-full, capture-region, import, up, down, delete, watermark, word, pdf, new, open, theme. No new dependency.
2. `build_toolbar` sets the icon when `spec.icon` is set; toolbar style `ToolButtonTextUnderIcon`, slightly larger icon size.
3. Tooltips keep the shortcut, e.g. "Capture the whole screen (F9)".
4. Icons re-tint when the theme changes.

## Acceptance criteria
- [x] Every toolbar button shows an icon and a tooltip
- [x] Icons are visible in light and dark themes
- [x] Existing toolbar tests still pass
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_gui.py`: every `MAIN_TOOLBAR` spec has an icon and its QAction's icon is not null.

## Ready-to-paste prompt
```
Work on docs/tasks/03-icon-toolbar.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
