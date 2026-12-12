# 114 · Hotkey captures are captioned from the focused control

role: frontend
depends: 109, 110, 112
size: M

**Story:** As a tester who presses the capture key right after opening a drop-down, I want the caption to read *Open the "Size" drop-down* instead of the page title, so that manual captures are described as well as recorded ones.
**Role:** frontend · **Size:** M · **Depends on:** 109, 110, 112 (and the owner's probe check on card 110) · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) §3. The owner asked that the page title is no longer used. Today `CaptureFlow` reads the window title before its overlay opens and `StepFlow.on_captured` turns it into the caption (**Confirmed**).

**How (our own choice; the developer may change details, not the criteria):**
- In `CaptureFlow.start`, where it reads `window_info.active_window()` today, also read `element_info.focused_element()` **before** any SnapDoc window or overlay appears; keep the window info for window capture's rectangle only.
- `captured` becomes `Signal(object, object)`: image and `ElementInfo | None`. Update its two receivers: `StepFlow.on_captured` and `quick_card.connect` (which ignores the arguments already).
- `StepFlow.on_captured(img, el)`: caption = `captioning.focus_caption(el)` when QSettings `auto_caption` is on, else ""; pass the source to `Document.add_image` as card 113 does.
- Captures started from SnapDoc's own button (not a hotkey) have no outside focus: caption "".

## Acceptance criteria
- [ ] Given a fake `focused_element` returning drop-down "Size", when the tester presses the region key and selects an area, then the caption is `Open the “Size” drop-down`.
- [ ] Given the capture was started from SnapDoc's own New capture button, then the caption is empty.
- [ ] Given `focused_element` returns None, then the caption is empty (not the window title).
- [ ] Given `auto_caption` is off, then the caption is empty and no source is stored.
- [ ] Given a window capture, then the captured rectangle is still the front window's (window info still used for that).
- [ ] Given the quick card is on, then it still appears after a capture.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py (`captured`, `start`, `_grab`, `_on_region`)
- src/snapdoc/gui/step_flow.py (`add_image`, `on_captured`)
- src/snapdoc/gui/quick_card.py (`connect` only)
- src/snapdoc/element_info.py and src/snapdoc/captioning.py (public functions only)

## Files to change
- src/snapdoc/gui/capture_flow.py
- src/snapdoc/gui/step_flow.py
- tests/test_capture_flow.py
- tests/test_gui.py (only the tests that emit `captured` with a title)

## Tests to add
- `tests/test_capture_flow.py`: `test_focus_read_before_overlay`, `test_button_capture_has_no_focus_caption`, `test_window_capture_still_uses_window_rect`.
- `tests/test_gui.py`: `test_hotkey_capture_caption_from_focus`, `test_no_focus_gives_empty_caption`, `test_auto_caption_off_no_source`, `test_quick_card_after_capture`.

## Ready-to-paste prompt
```
Do card 114 (docs/tasks/114-hotkey-smart-captions.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/114-hotkey-smart-captions.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: hotkey captures captioned from the focused control (card 114)".
```
