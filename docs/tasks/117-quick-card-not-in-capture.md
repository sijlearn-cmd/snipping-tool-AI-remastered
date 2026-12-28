# 117 · The quick card never appears in a screenshot

role: frontend
depends: —
size: S

**Story:** As a tester who captures several steps in a row, I want SnapDoc's own pop-up kept out of my screenshots, so that the evidence shows only the app under test.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** — (bug: found in the live app check, 2026-12-28)

**Why (reproduced on 0.3.0):** press F9 twice about 1.5 s apart: the second PNG contains the quick card from the first capture, bottom right. `CaptureFlow.start` hides the main window, but nothing hides the card (it stays up for 6 s, longer while hovered or typed in). The card also shows inside the frozen region overlay (F10).

**How (our own choice; the developer may change details, not the criteria):**
- `CaptureFlow`: a new signal (e.g. `starting`), emitted in `start()` once the capture is accepted (after the `busy` and `check_supported` checks), so it runs before `HIDE_DELAY_MS`. A repeat capture and mini mode both go through `start()`, so one signal covers them.
- `quick_card.connect`: on `starting`, close the open card. Its text is card 118's job.
- The recorder grabs the screen itself: also close the card when `RecorderFlow.toggled` reports that recording started. `recorder_flow` is built after `quick_card.connect(self)` runs, so connect that signal later in `main_window.py`.

## Acceptance criteria
- [x] Given the quick card is open, when any capture starts (full, region, repeat, window), then the card is hidden before the screen is grabbed.
- [x] Given that capture finishes, then one new card appears, for the new step.
- [x] Given the quick card is open, when recording starts, then the card closes.
- [x] Given a capture is refused (already busy, or the system blocks capture), then the open card stays.
- [x] Given mini mode is on, then the card is also hidden and the mini bar still comes back after the capture.
- [x] Each new test was seen to fail before the fix (say so in the PR). `test_refused_capture_keeps_card` describes behaviour that already worked, so it passed before the fix; it was seen to fail against a deliberately wrong fix (signal emitted before the refusal checks).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/quick_card.py (`popup`, `connect`, `_on_captured`)
- src/snapdoc/gui/capture_flow.py (`start`, `_grab`)
- src/snapdoc/gui/recorder_flow.py (`toggled` only)
- src/snapdoc/gui/main_window.py (`__init__`, `_build_mini_bar`)
- tests/test_quick_card.py (fixtures)

## Files to change
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/quick_card.py
- src/snapdoc/gui/main_window.py (only the recorder connection)
- tests/test_quick_card.py

## Tests to add
- `tests/test_quick_card.py`: `test_card_hidden_before_grab` (each mode; a fake grab records whether a card is visible), `test_new_card_after_second_capture`, `test_card_closes_when_recording_starts`, `test_refused_capture_keeps_card`, `test_card_hidden_in_mini_mode`.

## Ready-to-paste prompt
```
Do card 117 (docs/tasks/117-quick-card-not-in-capture.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/117-quick-card-not-in-capture.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: keep the quick card out of screenshots (card 117)".
```
