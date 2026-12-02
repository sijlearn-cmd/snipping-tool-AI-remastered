# 28 · Report layout settings and logo lookup (data only)

**Why:** The cover page, contents, 2-per-page and logo cards all need the same new fields and
helpers. Doing them once, first, keeps the exporter cards small and free of overlaps.

**Status:** todo  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Report templates

**Story:** As a tester, I want my report layout choices and my team's logo saved with the session
and template, so that every export uses them without me setting them again.

Design: [ADR 0001](../adr/0001-report-layout-and-logo.md) (read it first).

## Acceptance criteria
- [ ] Given a new `ReportSettings`, when it is created, then `cover_page` and `table_of_contents` are False, `steps_per_page` is 1 and `logo_path` is "" (reports look exactly as today)
- [ ] Given a session.json saved before this card (no new keys), when it is loaded, then it loads with those defaults
- [ ] Given a user template JSON with `"logo": "acme.png"` next to it, when templates are loaded, then the template's `logo` is the absolute path of that file
- [ ] Given a logo path that is missing, a folder, or not an image (e.g. a .txt renamed .png), when `common.logo_file` is called, then it returns None and logs a warning (never raises)
- [ ] Given `settings.logo_path` set and a template logo, when `common.logo_file` is called, then the settings path wins
- [ ] Given a very wide logo (2000×100 px), when `common.logo_size_in` sizes it for a 0.5 in height and 3 in max width, then the width is capped at 3 in and the shape is kept
- [ ] Given 5 steps and `steps_per_page` 2, when `common.step_pages` groups them, then it returns `[[0, 1], [2, 3], [4]]`; any value other than 2 gives one step per page
- [ ] ruff, ruff format, mypy, pytest pass; no file over 1000 lines

## Files to read
- CLAUDE.md, docs/adr/0001-report-layout-and-logo.md
- src/snapdoc/model.py (`ReportSettings` only)
- src/snapdoc/export/templates.py (`ReportTemplate`, `from_dict`, `load_user_templates`)
- src/snapdoc/export/common.py (`fit_image`, `step_heading`)
- tests/test_templates.py (style of existing tests)

## Files to change
- src/snapdoc/model.py: `ReportSettings.cover_page`, `table_of_contents`, `steps_per_page`, `logo_path`
- src/snapdoc/export/templates.py: `ReportTemplate.logo` (""), `logo_height_in` (0.5), `cover_logo_height_in` (1.2), `pair_gap_in` (0.25); resolve a relative `logo` against the JSON file's folder in `load_user_templates`
- src/snapdoc/export/common.py: `logo_file(settings, template) -> Path | None`, `logo_size_in(px_size, height_in, max_width_in)`, `step_pages(n, per_page) -> list[list[int]]`
- tests/test_templates.py

## Steps
1. Add the fields with defaults (old sessions load unchanged; no `FORMAT_VERSION` bump, see ADR).
2. `logo_file`: pick `settings.logo_path or template.logo`; return the path only if it is a file and
   `PIL.Image.open(...).verify()` succeeds; otherwise `log.warning` and return None.
3. `step_pages` and `logo_size_in` are pure functions (no files, no Qt).
4. Do not touch any exporter: cards 29-35 use these helpers.

## Tests to add
- `tests/test_templates.py`: `test_report_settings_layout_defaults`, `test_old_settings_dict_loads_with_defaults`,
  `test_user_template_relative_logo_resolved`, `test_logo_file_missing_or_not_image_returns_none`,
  `test_settings_logo_overrides_template`, `test_logo_size_caps_width`, `test_step_pages_pairs_and_odd_count`.

## Ready-to-paste prompt
```
Do card 28 (docs/tasks/28-report-layout-settings.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/28-report-layout-settings.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: report layout settings and logo lookup (card 28)".
```
