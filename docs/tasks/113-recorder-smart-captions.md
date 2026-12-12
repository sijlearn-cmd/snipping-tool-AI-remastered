# 113 · Recorder steps are captioned from the clicked control

role: frontend
depends: 109, 110, 112
size: M

**Story:** As a tester recording a run with **Record clicks**, I want each new step to read *Click "Add to Cart"* instead of "Click in <window title>", so that the report needs few or no edits.
**Role:** frontend · **Size:** M · **Depends on:** 109, 110, 112 (and the owner's probe check on card 110) · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) §3 and [ADR 0006](../adr/0006-captions-from-ui-automation.md) decision 4. Today `recorder.click_caption(title)` writes "Click in <title>" (**Confirmed**).

**How (our own choice; the developer may change details, not the criteria):**
- `RecorderFlow._on_click(x, y)`: start the element lookup **at once**, on a `QThreadPool` worker that calls `element_info.element_at(x, y)` (it has its own 300 ms budget); never call it inside the pynput callback. The screen grab still waits `SETTLE_MS`.
- `_grab` waits for that lookup's result (or its timeout) before adding the step; a result arriving for a click whose step was already added is dropped (token, as the OCR flow does).
- `recorder.click_caption` takes an `ElementInfo | None` and returns `captioning.click_caption(el)`; the window title is no longer used.
- `add_step` passes `source={"kind", "name"}` to `Document.add_image` when there is a named element, unless the name was dropped for privacy.
- QSettings `auto_caption` off → empty captions and no source.

## Acceptance criteria
- [ ] Given a fake `element_at` returning button "Add to Cart", when the recorder gets a click, then the new step's caption is `Click “Add to Cart”` and its caption source is `{"kind": "button", "name": "Add to Cart"}`.
- [ ] Given `element_at` returns None, then the caption is "Click here" and there is no source.
- [ ] Given a fake `element_at` that takes 1 s, then the step is still added within 1 s of the click, captioned "Click here".
- [ ] Given two quick clicks, then each step gets its own control's caption (no mix-up).
- [ ] Given `auto_caption` is off, then the caption is empty.
- [ ] Given any recorder step, then its caption never contains the window title.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/recorder.py
- src/snapdoc/gui/recorder_flow.py (`_on_click`, `_grab`, `add_step`)
- src/snapdoc/gui/redaction_flow.py (how a `QRunnable` result and its token come back; the pattern only)
- src/snapdoc/element_info.py and src/snapdoc/captioning.py (public functions only)

## Files to change
- src/snapdoc/recorder.py
- src/snapdoc/gui/recorder_flow.py
- tests/test_recorder.py

## Tests to add
- `tests/test_recorder.py`: `test_click_caption_from_element`, `test_click_without_element`, `test_slow_lookup_still_adds_step`, `test_two_clicks_keep_their_captions`, `test_auto_caption_off`, `test_no_window_title_in_caption`.

## Ready-to-paste prompt
```
Do card 113 (docs/tasks/113-recorder-smart-captions.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/113-recorder-smart-captions.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: recorder steps captioned from the clicked control (card 113)".
```
