# 115 · "Written from your click" in the details panel, and an on/off switch

role: frontend
depends: 108, 112
size: S

**Story:** As a tester, I want to see which control a caption was written from, and to turn smart captions off if I prefer typing, so that I trust the captions and stay in control.
**Role:** frontend · **Size:** S · **Depends on:** 108, 112 · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) §3 (last acceptance line) and the recommended design on the canvas. QSettings `auto_caption` exists but has no switch in the app (**Confirmed**: only `step_flow.py` reads it).

**How (our own choice; the developer may change details, not the criteria):**
- `StepDetails`: under the caption, a small info box "Written from your click — button “Add to Cart”" with a pointer icon (from `gui/icons.py`), shown only when `Document.caption_source(step_id)` is set. It disappears as soon as the tester edits the caption.
- The **More** menu gets a checkable **Captions from clicks** item bound to QSettings `auto_caption` (default on). Its tooltip: "Write each step's caption from the control you clicked (Windows)".
- Colours and text roles from `theme.py` only (the guard test forbids hex colours in `gui/`).

## Acceptance criteria
- [ ] Given a step with a caption source, when it is opened, then the panel shows "Written from your click — button “Add to Cart”".
- [ ] Given the tester types in the caption, then the info box hides.
- [ ] Given a step with no caption source, then no info box is shown.
- [ ] Given the tester unticks **Captions from clicks**, when SnapDoc restarts, then it is still unticked and QSettings `auto_caption` is false.
- [ ] Given dark theme, then the info box text meets 4.5 : 1 contrast (theme token test).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_details.py
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` "more" menu and its handlers only)
- src/snapdoc/document.py (`caption_source` only)
- src/snapdoc/gui/theme.py (`set_role`, tokens only)

## Files to change
- src/snapdoc/gui/step_details.py
- src/snapdoc/gui/main_window.py
- tests/test_step_details.py
- tests/test_gui.py

## Tests to add
- `tests/test_step_details.py`: `test_source_box_shown`, `test_source_box_hides_on_edit`, `test_no_source_no_box`, `test_source_box_contrast_dark`.
- `tests/test_gui.py`: `test_captions_from_clicks_toggle_saved`.

## Ready-to-paste prompt
```
Do card 115 (docs/tasks/115-caption-source-panel.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/115-caption-source-panel.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: show where a caption came from, and a switch (card 115)".
```
