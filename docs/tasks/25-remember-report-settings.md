# 25 · Remember tester, environment, header and footer between app runs

**Why:** Testers retype the same details every run; today only new sessions in the same app run keep them.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Remember tester, environment, header and footer

## Files to read
- CLAUDE.md, src/snapdoc/gui/settings_panel.py, src/snapdoc/gui/session_controller.py (how `carry_over` is passed to `Document.new`)

## Files to change
- src/snapdoc/gui/session_controller.py, src/snapdoc/gui/settings_panel.py, tests/test_gui.py (or a new small test file)

## Steps
1. When settings change, save tester, environment, header_text and footer_text to QSettings (keys under `report_defaults/`).
2. On app start / New session with no open session, build the `carry_over` `ReportSettings` from those keys.
3. Never store the report title, watermark or step data.

## Acceptance criteria
- [ ] Set tester + footer, restart the app (new QSettings object): New session pre-fills them
- [ ] Title and watermark are not remembered
- [ ] ruff, ruff format, mypy, pytest pass; no file over 1000 lines
