# 108 · Step details panel on the right

role: frontend
depends: —
size: M

**Story:** As a tester, I want the caption, result and notes of the open step in a panel on the right, with the report's Test case ID, Tester and Environment below them, so that the screenshot gets the whole middle of the window.
**Role:** frontend · **Size:** M · **Depends on:** — (runs in the wave after 106: both change `main_window.py`) · **Roadmap item:** Round 12: makeover (R3)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) T5. Today the caption, result chips and expected/actual fields sit above and below the screenshot, and the report fields take a strip across the top. Put details beside the thing they describe **[Best practice: Fitts's law, inspector panels in Snagit and Figma]**.

**How (our own choice; the developer may change details, not the criteria):**
- New `gui/step_details.py`: `StepDetails(QWidget)`, about 320 px wide, top to bottom: "Step N of M" title, Caption (the existing `CaptionEdit`), Result (the existing result chips), Expected result, Actual result, a stretch, then a **Report** section that hosts the existing `ReportHeader` widget and an **Edit report details…** link that opens the Export dialog.
- `StepEditor` builds the `StepDetails` and keeps its public API (`caption`, `captionEdited`, `statusChanged`, `noteEdited`, `set_step`, `set_position`), so `step_flow.py` does not change. It exposes the panel as `editor.details`.
- `MainWindow` puts `editor.details` to the right of the editor (a splitter, so the tester can resize it; the width is saved like the step list's) and moves `ReportHeader` from the top strip into it. The first-run tips stay where they are.
- At 1024 px the panel can shrink to 260 px; nothing is cut off.

## Acceptance criteria
- [ ] Given a step is open, then its caption, result chips, expected and actual fields are in the right panel and the screenshot area has no caption above it or notes below it.
- [ ] Given the tester edits the caption in the panel, then the step list row and `Document` update as today.
- [ ] Given the window is 1280 × 800, then the screenshot area is at least 540 px tall (about 480 px today, see `docs/design/round12-evidence/`).
- [ ] Given the tester types a Tester name in the panel's Report section, then it is saved and used by the export as today.
- [ ] Given the tester drags the splitter, when SnapDoc restarts, then the panel keeps its width.
- [ ] Given no step is open, then the panel shows the Report section and an empty-state line ("Capture a step to see its details").
- [ ] Error case: given a saved panel width wider than the window, then the panel opens at its default width.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_editor.py (`__init__`, `_result_bar`, `set_step`, `set_position`)
- src/snapdoc/gui/step_header.py (class names and signals only)
- src/snapdoc/gui/main_window.py (the layout build around `ReportHeader` and the splitter only)
- src/snapdoc/gui/report_header.py (public API only)

## Files to change
- src/snapdoc/gui/step_details.py (new)
- src/snapdoc/gui/step_editor.py
- src/snapdoc/gui/main_window.py
- tests/test_step_details.py (new)

## Tests to add
- `tests/test_step_details.py`: `test_details_on_right_of_preview`, `test_caption_edit_updates_document`, `test_preview_at_least_540_high`, `test_report_fields_in_panel_saved`, `test_splitter_width_remembered`, `test_empty_state`, `test_oversized_saved_width_resets`.

## Ready-to-paste prompt
```
Do card 108 (docs/tasks/108-step-details-panel.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/108-step-details-panel.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: step details panel on the right (card 108)".
```
