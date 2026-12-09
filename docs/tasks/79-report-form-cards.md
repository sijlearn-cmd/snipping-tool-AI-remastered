# 79 · Report form as flat setting cards

role: frontend
depends: —
size: M

**Story:** As a tester, I want the report settings laid out as clean cards with headings, so that the form is easy to scan and can move into the Export dialog.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U4; groundwork for U2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U4: group titles sit outside double-bordered boxes and the scroll bar overlaps the frame. Owner's answer (§8 #3): move most report settings into the Export dialog. This card lifts the form out of `SettingsPanel` into a reusable widget so card 80 can put it in the dialog.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/report_form.py`: `ReportForm(QWidget)` with the fields from `SettingsPanel._make_fields`, grouped into flat cards (heading + rows, no nested borders, Windows 11 Settings style), `set_settings`, `settings`, `changed` signal, and a `sections` argument so a caller can show only some groups ("header": title, tester, case, environment; "report": description, template, layout, header/footer, watermark, logo, quality). `SettingsPanel` keeps its public API (`set_settings`, `set_image_quality`, `set_watermark_on`, `f_*` attributes used by tests and `quality_menu`) but builds its body from `ReportForm`. The card style is a `card` object name or property in the `theme.py` QSS (tokens only, no hex in the widget).

## Acceptance criteria
- [x] Given the settings panel, then it shows the same fields and values as before (existing `tests/test_settings_panel.py` stays green).
- [x] Given `ReportForm(sections={"report"})`, then title, tester, case ID and environment are not shown and the rest are.
- [x] Given a change in any field, then `changed` fires once and `settings` holds the new value.
- [x] Given both themes, then card headings and frames use theme tokens (colour-guard test green) and there is one border per card, not two.
- [x] Given `settings_panel.py`, then it is shorter than before (the form moved out).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/settings_panel.py
- src/snapdoc/gui/theme.py (QSS template and `set_role` only)
- docs/ARCHITECTURE.md ("Add a theme colour or text role", "Add a report setting")

## Files to change
- src/snapdoc/gui/report_form.py (new)
- src/snapdoc/gui/settings_panel.py
- src/snapdoc/gui/theme.py
- tests/test_report_form.py (new)

## Tests to add
- `tests/test_report_form.py`: `test_round_trip_settings`, `test_sections_filter`, `test_changed_fires_once`, `test_card_style_uses_tokens`

## Ready-to-paste prompt
```
Do card 79 (docs/tasks/79-report-form-cards.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/79-report-form-cards.md (not CHANGELOG.md, not the board),
and open a PR titled "refactor: report form as flat setting cards (card 79)".
```

> Note (orchestrator, 2026-12-09): the first sonnet session stalled twice asking for a go-ahead; the card was rerun on opus (playbook usage.md).
