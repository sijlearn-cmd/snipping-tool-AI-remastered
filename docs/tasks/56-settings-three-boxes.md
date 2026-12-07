# 56 · Settings panel: three boxes, labels above fields, no empty gaps

role: frontend
depends: 51
size: M

**Story:** As a tester filling in a report, I want the settings grouped into three short boxes with labels above
the fields, so that I find each setting quickly in a narrow panel.
**Role:** frontend · **Size:** M · **Depends on:** 51 (same file) · **Roadmap item:** UI revamp (fixes)

**Why:** Today the panel is one long two-column form of 17 fields, and the Logo row has ~180 px of empty space. The
mockup has three titled boxes with labels above the fields. Owner chose **3 boxes, like the mockup** (2026-12-07).
Full requirement: [UI_FIX_REQUIREMENTS.md R1, gap G6](../UI_FIX_REQUIREMENTS.md#r1-make-the-built-ui-match-the-mockup);
pictures: [today](../design/round7-evidence/today-dark-open.png) vs [mockup](../design/ui-revamp-dark.png).

## Acceptance criteria
- [x] Given the panel is open, then the fields sit in three titled boxes, in this order:
      **Report**: Title, Test case ID, Tester, Environment, Description ·
      **Layout**: Header, Footer, Template, Cover page, Table of contents, Screenshots per page, Logo, Show capture time on each step, Page numbers in footer, Include OS, screens and SnapDoc version ·
      **Watermark**: Show watermark, Watermark text
- [x] Given each text field and combo box, then its label sits **above** it (check boxes keep their label beside the box)
- [x] Given no logo chosen, then the Logo row is no taller than one button row; with a bad logo, the warning shows under it
- [x] Given a window shorter than the panel, then the panel **scrolls** vertically; no horizontal scroll bar; the header row with the collapse/expand button (card 51) stays at the top and does not scroll
- [x] Given box titles, then they use the `body_strong` role, and box corners use `RADIUS["overlay"]` (8 px)
- [x] Regression: every field still reads and writes `ReportSettings` as before; all tests in `tests/test_settings_panel.py` and `test_report_defaults_survive_restart` (tests/test_gui.py) pass unchanged; keep every `f_*` attribute name
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R1 gap G6 only)
- src/snapdoc/gui/settings_panel.py (after card 51 is merged)
- src/snapdoc/gui/theme.py (`set_role`, `RADIUS` only)
- tests/test_settings_panel.py

## Files to change
- src/snapdoc/gui/settings_panel.py (if it passes 300 lines, move the box-building into `gui/settings_form.py`: same job, new file)
- tests/test_settings_panel.py

## Steps
1. Tests first: box titles and order, label above field, logo row height, scrolls when short.
2. Use one `QGroupBox` per box with a `QVBoxLayout` (label, then field) inside a `QScrollArea`; the header row stays outside the scroll area.
3. Find why the Logo row is tall (likely a stretch or size policy) and fix that, rather than forcing a height.

## Tests to add
- `tests/test_settings_panel.py`: `test_three_boxes_in_order`, `test_labels_above_fields`, `test_logo_row_is_compact`,
  `test_panel_scrolls_when_short_and_header_stays`, `test_all_fields_still_round_trip`.

## Ready-to-paste prompt
```
Do card 56 (docs/tasks/56-settings-three-boxes.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Card 51 must be merged first. Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/56-settings-three-boxes.md (not CHANGELOG.md, not the board),
attach before/after pictures from scripts/render_ui.py (card 57) in both themes to the PR,
and open a PR titled "fix: report settings in three boxes with labels above fields (card 56)".
```
