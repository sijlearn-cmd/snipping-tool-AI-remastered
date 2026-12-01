# 21 · Pass/Fail status and expected vs actual per step

**Why:** Turns screenshots into real test evidence that maps to a test case result.

**Size:** M  ·  **Depends on:** card 04, card 03

## Files to read
- CLAUDE.md
- core/session.py — Step
- core/export/docx.py, core/export/pdf.py — step heading/caption part
- gui/main_window.py — caption box area

## Files to change
- core/session.py (Step.status: ''|'pass'|'fail'|'blocked', expected, actual)
- core/export/docx.py, core/export/pdf.py (status chip + expected/actual lines; summary count on cover)
- gui/main_window.py (status buttons + two optional fields under the caption)
- tests/test_report.py

## Steps
1. New fields default empty and are omitted from export when empty (old reports look the same).
2. Cover page: 'Result: 4 passed, 1 failed' when any status is set.
3. List shows a small coloured dot per status. Shortcuts Ctrl+P / Ctrl+F for pass/fail on the current step.

## Acceptance criteria
- [ ] Status, expected and actual are saved and exported
- [ ] Report without statuses is unchanged
- [ ] Summary counts are right
- [ ] `pytest -q` passes

## Tests to add
- Export tests: docx contains 'Expected'/'Actual' text only when set; summary counts.

## Ready-to-paste prompt
```
Work on docs/tasks/21-pass-fail-expected-actual.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 21: Pass/Fail status and expected vs actual per step".
```
