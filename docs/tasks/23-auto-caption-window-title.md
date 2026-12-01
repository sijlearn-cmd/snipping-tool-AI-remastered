# 23 · Auto caption from the active window title

**Why:** Pre-fills a useful caption so testers type less.

**Size:** S  ·  **Depends on:** card 17

## Files to read
- CLAUDE.md
- core/window_info.py
- gui/main_window.py — `_do_capture`, `add_image`

## Files to change
- core/captioning.py (new: `suggest_caption(window_title, app_name) -> str`)
- gui/main_window.py (use it when caption is empty; setting to turn off)
- tests/test_captioning.py

## Steps
1. Strip browser suffixes (' - Google Chrome', ' — Mozilla Firefox', ' - Microsoft Edge'), trim, max 80 chars: e.g. 'Checkout – Demo Shop'.
2. Read the window title **after** SnapDoc hides itself, so the active window is the app under test, not SnapDoc.
3. Caption is pre-filled and fully selected so typing replaces it.

## Acceptance criteria
- [ ] Captions pre-fill from window titles on Windows
- [ ] Setting off = empty captions as today
- [ ] Never crashes when no title
- [ ] `pytest -q` passes

## Tests to add
- test_captioning.py: browser suffix stripping, empty input, long titles.

## Ready-to-paste prompt
```
Work on docs/tasks/23-auto-caption-window-title.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 23: Auto caption from the active window title".
```
