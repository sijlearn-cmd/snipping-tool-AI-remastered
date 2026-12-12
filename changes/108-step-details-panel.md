## Changelog
- **Step details panel:** the caption, Pass / Fail / Blocked result and Expected / Actual notes of the open step now sit in a panel on the right, with the report's Test case ID, Tester and Environment below them and an "Edit report details…" link. The screenshot gets the whole middle of the window. Drag the divider to resize the panel; SnapDoc remembers the width.

## Learning
Putting details beside the thing they describe (card 108)
An inspector panel (as in Snagit or Figma) keeps a step's fields next to its screenshot instead of above and below it, so the picture can be taller. In code, `StepDetails` is its own widget and the main window places it in a three-way splitter; `QSettings` remembers the width, and a saved width that no longer fits the window is ignored in favour of the default.

## Notes for the manager
- `StepEditor.header` is kept as an alias of `editor.details`, so callers using `set_status`, `heading_text` etc. still work. `step_flow.py` is unchanged.
- `ReportHeader` is hosted as is; `StepDetails` re-lays its three fields one per row (a 320 px column is too narrow for the old one-row strip). `report_header.py` is unchanged.
- Two existing tests described the old layout and were updated outside the card's file list: `tests/test_step_editor.py::test_details_beside_preview` (was `test_header_above_preview`) and `tests/test_gui.py::test_three_panes_editor_in_the_middle` (was `test_two_panes_wider_editor`; the editor now shares width with the panel, so the bar is 640 px, not 930 px).
- CLAUDE.md's file table still says "header strip" for `report_header.py`; the manager may fold in: "Step details panel (caption, result, notes + hosts the report header): `gui/step_details.py`".
- New QSettings key: `layout/details_width` (px).
