# 99 · Header fields and first-run tips sized to their content

role: frontend
depends: —
size: S

**Story:** As a tester on a wide screen, I want the Test case ID, Tester and Environment fields and the first-run tips to sit together at a sensible width, so that the top of the window is easy to scan instead of three 600-px boxes and tips spread edge to edge.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 3)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §3. `report_header.py` and `first_run.py` give every field / tip stretch 1, so on 1920 px each grows to ~600 px. Size inputs to the expected content **[Best practice: Fluent 2 / NN/g form-field width]**; keep related items close **[Best practice: Gestalt proximity]**.

**How (our own choice; the developer may change details, not the criteria):**
- Header strip: Test case ID max ~180 px, Tester max ~240 px, Environment max ~240 px (min widths ~120 px); a stretch at the end of the row takes the spare room. Labels and fields keep 4 px / 16 px spacing (theme `SPACING`).
- First-run tips: each tip label has no stretch; tips are left-aligned with 24 px between them, numbered as today; a stretch before **Got it** keeps the button on the right. Long tips word-wrap instead of being cut off.
- Narrow windows (1024 px): fields shrink to their minimum before anything is cut off.

## Acceptance criteria
- [x] Given a 1920 px wide window, then the three header fields are no wider than their maximums and sit together on the left.
- [x] Given a 1024 px wide window, then all three fields and labels are fully visible.
- [x] Given the tips strip on a 1920 px window, then the three tips are left-aligned next to each other and **Got it** is at the right edge.
- [x] Error case: given a Test case ID longer than the field, then the field scrolls its text (no truncation of stored data) and the tooltip shows the full value.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/report_header.py
- src/snapdoc/gui/first_run.py
- src/snapdoc/gui/theme.py (`SPACING` only)

## Files to change
- src/snapdoc/gui/report_header.py
- src/snapdoc/gui/first_run.py
- tests/test_report_header.py
- tests/test_first_run.py

## Tests to add
- `tests/test_report_header.py`: `test_fields_capped_on_wide_window`, `test_fields_visible_on_narrow_window`, `test_long_value_tooltip`.
- `tests/test_first_run.py`: `test_tips_left_aligned_got_it_right`.

## Ready-to-paste prompt
```
Do card 99 (docs/tasks/99-compact-header-tips.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/99-compact-header-tips.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: header fields and first-run tips sized to their content (card 99)".
```
