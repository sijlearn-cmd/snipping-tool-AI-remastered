# 87 · Give focus back to the app under test

role: frontend
depends: 86
size: S

**Story:** As a tester, I want focus to go back to the app I'm testing after I use the quick card, so that my next key press goes to that app, not SnapDoc.
**Role:** frontend · **Size:** S · **Depends on:** 86 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G2 "Done when": "…and focus returns to the app under test".

**How (our own choice; the developer may change details, not the criteria):**
`window_info.py` gains `foreground_handle(platform=None) -> int | None` and `activate(handle, platform=None) -> bool` (Windows: `GetForegroundWindow` / `SetForegroundWindow`; None / False elsewhere; errors return None/False). `QuickCard` stores the handle before it shows and, when it closes after the tester typed or clicked, calls `activate`. The Win32 calls go through an injectable object so tests run on Linux.

## Acceptance criteria
- [x] Given a fake user32 whose foreground is handle 42, when the quick card closes after a Fail click, then `SetForegroundWindow(42)` is called once.
- [x] Given the card fades out with no interaction, then `activate` is not called (focus never left the app).
- [x] Given Linux, then `foreground_handle()` is None and closing the card calls nothing.
- [x] Given `SetForegroundWindow` raises, then `activate` returns False and the card still closes.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/window_info.py
- src/snapdoc/gui/quick_card.py

## Files to change
- src/snapdoc/window_info.py
- src/snapdoc/gui/quick_card.py
- tests/test_window_info.py (new)
- tests/test_quick_card.py

## Tests to add
- `tests/test_window_info.py`: `test_foreground_none_off_windows`, `test_activate_errors_return_false`; `tests/test_quick_card.py`: `test_focus_returned_after_click`, `test_no_activate_on_fade`

## Ready-to-paste prompt
```
Do card 87 (docs/tasks/87-quick-card-focus.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/87-quick-card-focus.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: quick card gives focus back (card 87)".
```
