# 07 · Spacing, rounded panels, collapsible settings, friendly empty state

**Why:** Makes the app feel finished and tells new users what to do first.

**Size:** S  ·  **Depends on:** card 06

## Files to read
- CLAUDE.md
- gui/main_window.py — `_build_body`
- gui/preview.py — `paintEvent`
- gui/theme.py

## Files to change
- gui/settings_panel.py (new: move the Report settings form here)
- gui/main_window.py
- gui/preview.py
- gui/theme.py

## Steps
1. Move the settings QGroupBox into `SettingsPanel(QWidget)` that emits `changed`; MainWindow keeps its logic.
2. Add a collapse button (chevron) to the panel header; collapsed state saved in QSettings.
3. Panels: 12 px padding, 8 px radius, subtle border via theme QSS; consistent 8 px spacing.
4. Empty state in Preview when there are no steps: large camera icon + “Press F9 to capture the full screen, F10 for a region” + an Import Images link-button.

## Acceptance criteria
- [ ] Settings panel collapses/expands and remembers it
- [ ] Empty state shows with zero steps and disappears after the first capture
- [ ] No behaviour change in settings saving
- [ ] `pytest -q` passes

## Tests to add
- Smoke test: SettingsPanel round-trips a ReportSettings (set → read back equal).

## Ready-to-paste prompt
```
Work on docs/tasks/07-layout-empty-state.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 07: Spacing, rounded panels, collapsible settings, friendly empty state".
```
