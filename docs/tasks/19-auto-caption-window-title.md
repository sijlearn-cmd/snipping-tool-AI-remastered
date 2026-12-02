# 19 · Caption pre-filled from the window title

**Why:** Less typing on long runs (part of the Steps Recorder replacement).

**Size:** S  ·  **Depends on:** card 12  ·  **Roadmap item:** Auto-capture on click

## Files to read
- CLAUDE.md
- src/snapdoc/window_info.py
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/main_window.py — `add_image`

## Files to change
- src/snapdoc/captioning.py (new, no Qt: `suggest_caption(title)`)
- src/snapdoc/gui/capture_flow.py (read the title after hiding; emit it with the image)
- src/snapdoc/gui/main_window.py (use it as the caption, selected so typing replaces it)

## Steps
1. Strip browser suffixes (" - Google Chrome", " — Mozilla Firefox", " - Microsoft Edge", " - Brave"), trim, max 80 characters.
2. A setting (QSettings) turns it off.

## Acceptance criteria
- [x] On Windows, captions pre-fill from the window title
- [x] Off = empty captions as today
- [x] Missing title never crashes
- [x] ruff, mypy and pytest pass; no file over 300 lines

## Tests to add
- `tests/test_captioning.py`: suffix stripping, empty, very long.

## Ready-to-paste prompt
```
Work on docs/tasks/19-auto-caption-window-title.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
