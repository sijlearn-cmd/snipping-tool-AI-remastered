# 86 · Quick card after each capture

role: frontend
depends: —
size: M

**Story:** As a tester capturing with hotkeys, I want a small card in the screen corner after each capture where I can type the caption and click Pass or Fail, so that I record details while I remember them without going back to SnapDoc.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G2 and §5 U9.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/quick_card.py`: `QuickCard(QWidget)`, a frameless, always-on-top tool window (`Qt.Tool | FramelessWindowHint | WindowStaysOnTopHint`, `WA_ShowWithoutActivating`) in the bottom-right of the screen the capture came from. It shows the thumbnail, the caption box pre-filled with the step's caption (already suggested by `captioning`), **✓ Pass**, **✕ Fail**, **Mark up** (raises SnapDoc on that step) and **Undo capture** (removes the step). It fades after 6 s unless the pointer is over it or the caption has focus. All edits go through `Document` (`set_caption`, `set_status`, `remove`) and autosave. A `connect(window)` function wires it to new steps from `CaptureFlow.captured` (not from imports or the recorder); one line in `main_window.py` calls it, plus a checkable **⋯ › Show quick card after capture** (QSettings `capture/quick_card`, default on).

## Acceptance criteria
- [ ] Given a hotkey capture, then the quick card appears without taking focus (the active window doesn't change) and shows the new step's thumbnail and caption.
- [ ] Given the card, when the tester types "Login fails" and clicks Fail, then the step has that caption and status Fail, the session autosaves, and the card closes.
- [ ] Given **Undo capture**, then the step is removed and the card closes.
- [ ] Given **Mark up**, then the main window comes to the front with that step selected.
- [ ] Given no interaction, then the card closes after 6 s (timer driven in the test); given the pointer over it, it stays.
- [ ] Given the setting turned off, then no card appears after a capture.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py (`captured` signal only)
- src/snapdoc/gui/main_window.py (`__init__`, `_build_settings_menu_item`)
- src/snapdoc/document.py (`set_caption`, `set_status`, `remove` signatures)

## Files to change
- src/snapdoc/gui/quick_card.py (new)
- src/snapdoc/gui/main_window.py (one call + menu item)
- tests/test_quick_card.py (new)

## Tests to add
- `tests/test_quick_card.py`: `test_shows_without_focus`, `test_caption_and_fail_saved`, `test_undo_capture_removes_step`, `test_mark_up_selects_step`, `test_fades_unless_hovered`, `test_setting_off_no_card`

## Ready-to-paste prompt
```
Do card 86 (docs/tasks/86-quick-card.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/86-quick-card.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: quick card after each capture (card 86)".
```
