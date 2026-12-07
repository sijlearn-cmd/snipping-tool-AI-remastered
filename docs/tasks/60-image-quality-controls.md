# 60 · Image quality drop-down: settings panel and Export menu

role: frontend
depends: 58
size: M

**Story:** As a tester, I want to pick the image quality in the settings panel or straight from the Export menu, and see
roughly how big the file will be, so that I choose knowingly without an extra pop-up on every export.
**Role:** frontend · **Size:** M · **Depends on:** 58 · **Roadmap item:** — (bug: report file size)

**Why:** the owner chose "no pop-up". Microsoft's Windows guidance prefers UI in context and split buttons for variations
of a command; Word and Acrobat use one saved setting with named choices. See
[REPORT_SIZE_REQUIREMENTS.md](../REPORT_SIZE_REQUIREMENTS.md) §2 and R4.

## Acceptance criteria
- [x] Given the settings panel's Report box, then it has an `Image quality` drop-down (label above the field, like the others) listing the four `QUALITIES` labels in registry order, with a tooltip "Word, PDF and HTML reports. Markdown and JSON keep the original screenshots."
- [x] Given a session with `image_quality = "high"`, when it loads, then the drop-down shows "High"; when the user picks another choice, then `ReportSettings.image_quality` changes through the panel's normal edit path (and the session autosaves, like other settings)
- [x] Given the Export split button's menu, then below the formats (after a separator) there is a `Quality` sub-menu with the four choices as checkable, exclusive actions, the current one ticked
- [x] Given the menu opens, then each choice shows an estimate, e.g. `Standard (recommended)  ≈ 2.5 MB`, from `image_quality.estimate_bytes` over the current steps' rendered images; with no steps, no size is shown
- [x] Given the user picks a choice in the sub-menu, then the settings panel's drop-down shows the same choice (one source of truth: both edit `ReportSettings.image_quality` via `Document`/the panel, never a second copy in QSettings)
- [x] Given the estimate is slow for many steps, then it samples at most 3 images (card 58's `sample`) and the menu opens in under ~0.5 s for 50 steps
- [x] Given `tests/test_architecture.py`, then it still passes (no hex colours, gui-only Qt, file size limits); `settings_panel.py` may pass 300 lines (warning only), but the menu code goes into a new `gui/quality_menu.py`, not into `main_window.py`
- [x] Given `docs/USER_GUIDE.md`, then the export section explains the four choices in one short table and says the screenshots in the session are never changed
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; attach `scripts/render_ui.py` pictures (both themes) of the settings panel and, if it can be grabbed, the Export menu

## Files to read
- CLAUDE.md
- docs/REPORT_SIZE_REQUIREMENTS.md (§3 R1, R4)
- src/snapdoc/gui/settings_panel.py (`_make_fields`, `_build`, `_read`, `set_settings` only)
- src/snapdoc/gui/main_window.py (`MAIN_TOOLBAR` export entry and where the export menu is built only)
- src/snapdoc/export/image_quality.py (public functions only, from card 58)

## Files to change
- src/snapdoc/gui/settings_panel.py
- src/snapdoc/gui/quality_menu.py (new: builds the sub-menu, fills estimates on `aboutToShow`)
- src/snapdoc/gui/main_window.py (wire only: add the sub-menu to the Export menu, connect it to the panel)
- tests/test_settings_panel.py, tests/test_quality_menu.py (new); docs/USER_GUIDE.md

## Steps
1. Fill the estimate on the menu's `aboutToShow`, not at startup, so the toolbar stays fast.
2. Format sizes in one helper (`≈ 2.5 MB`, `≈ 800 KB`), tested without Qt if it lives outside `gui/`.

## Tests to add
- `tests/test_settings_panel.py`: `test_image_quality_dropdown_lists_choices`, `test_image_quality_loads_and_saves`
- `tests/test_quality_menu.py`: `test_submenu_has_four_exclusive_choices`, `test_pick_updates_settings_and_panel`,
  `test_estimates_shown_when_steps_exist`, `test_no_sizes_without_steps`

## Ready-to-paste prompt
```
Do card 60 (docs/tasks/60-image-quality-controls.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/60-image-quality-controls.md (not CHANGELOG.md, not the board),
attach before/after pictures from scripts/render_ui.py (both themes) to the PR,
and open a PR titled "feat: image quality drop-down in settings and Export menu (card 60)".
```
