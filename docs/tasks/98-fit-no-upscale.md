# 98 · "Fit" never enlarges a small screenshot

role: frontend
depends: —
size: S

**Story:** As a tester, I want small screenshots shown at their real size (100 %) when they already fit, so that they look sharp instead of blurry and stretched.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 3)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §3: a 956 x 488 screenshot was shown at 139 %. `viewport.fit_zoom` clamps to `MAX_ZOOM` (800 %), so Fit blows small images up. Windows Photos and Snipping Tool show small images at 100 % **[Best practice]**.

**How (our own choice; the developer may change details, not the criteria):**
- `viewport.py`: `fit_zoom()` caps at 1.0 (`_clamp(min(aw, ah), MIN_ZOOM, 1.0)`). The tester can still zoom in past 100 % with + / wheel (unchanged).
- The zoom label then reads "100 %" for small images in Fit mode; "Fit" stays the active mode, so a window resize still re-fits.

## Acceptance criteria
- [x] Given a 956 x 488 screenshot in a 1400 x 700 view, when Fit runs, then the zoom is exactly 1.0.
- [x] Given a 1920 x 1080 screenshot in a 1400 x 700 view, when Fit runs, then the zoom is below 1.0 and the whole image is visible (unchanged).
- [x] Given a small image at Fit, when the tester presses + , then it zooms past 100 % as before.
- [x] Error case: given a 1 x 1 image, then Fit gives 1.0 and nothing divides by zero.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/viewport.py

## Files to change
- src/snapdoc/viewport.py
- tests/test_viewport.py

## Tests to add
- `tests/test_viewport.py`: `test_fit_does_not_upscale_small_image`, `test_fit_shrinks_big_image`, `test_zoom_in_past_100_after_fit`, `test_fit_tiny_image`.

## Ready-to-paste prompt
```
Do card 98 (docs/tasks/98-fit-no-upscale.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/98-fit-no-upscale.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: Fit never enlarges a small screenshot (card 98)".
```
