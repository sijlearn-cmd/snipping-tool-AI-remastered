# 57 · UI render script: pictures of the real window for every UI pull request

role: qa
depends: —
size: S

**Story:** As the owner, I want every UI pull request to show pictures of the real running window in both themes,
so that I can compare it with the mockup before merging instead of finding gaps after installing.
**Role:** qa · **Size:** S · **Depends on:** — · **Roadmap item:** — (process: Round 6 shipped UI that didn't match the mockup)

**Why:** Round 6 cards were checked against code facts, but nobody looked at the running window, so 9 visual gaps
shipped. The BA session rendered the app offscreen to find them; this card turns that into a repeatable tool.
See [UI_FIX_REQUIREMENTS.md §0](../UI_FIX_REQUIREMENTS.md#0-summary) and the [evidence pictures](../design/round7-evidence/).

## Acceptance criteria
- [x] Given `QT_QPA_PLATFORM=offscreen python scripts/render_ui.py out/`, then it writes these PNGs at 1280 × 800 (device scale 1), for **light and dark**: `main-<theme>.png` (5 sample steps, one with a long caption, one Pass and one Fail), `settings-collapsed-<theme>.png`, `colour-popover-<theme>.png` (Box tool active), `export-menu-<theme>.png` if the menu can be grabbed offscreen (else skip it and say so in the script's help)
- [x] Given `--scale 2`, then the PNGs are at device scale 2 (for pictures a person will look at)
- [x] Given the script runs, then it uses a temporary folder and temporary QSettings, never the user's real session or settings, and no global hotkeys
- [x] Given the sample steps, then they are generated images (no real screenshots, no personal data)
- [x] Given an output folder that doesn't exist, then it is created; given a run error, then the script exits non-zero with a one-line message
- [x] Given `docs/DEVELOPER_GUIDE.md`, then a short section "Check the look before a UI PR" says how to run it, and that UI PRs attach before/after pictures in both themes for the owner to compare with `docs/design/`
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- src/snapdoc/gui/main_window.py (`MainWindow.__init__` arguments, `add_image`, `_set_theme` only)
- src/snapdoc/gui/colour_bar.py (`set_tool`, `_open_popover`, `popover` only)
- src/snapdoc/gui/settings_panel.py (`set_collapsed` only)
- docs/DEVELOPER_GUIDE.md (outline only, to place the new section)

## Files to change
- scripts/render_ui.py (new)
- tests/test_render_ui.py (new)
- docs/DEVELOPER_GUIDE.md

## Steps
1. Build the window like the tests do: `MainWindow(base_dir=tmp, qsettings=QSettings(tmp/"s.ini", IniFormat), global_hotkeys=False)`.
2. Use public methods where they exist; if you must call a private one (`_set_theme`, `_open_popover`), keep it in one
   helper and note it, so a later refactor knows the script depends on it.
3. Grab widgets with `QWidget.grab()`; the pop-over is its own window, so grab it separately.
4. Keep the script under 150 lines; it is a tool, not app code (scripts/ may import Qt).

## Tests to add
- `tests/test_render_ui.py`: `test_writes_all_pngs_for_both_themes` (run `main([str(tmp_path)])`, check files exist and are
  the right size), `test_scale_two_doubles_size`, `test_does_not_touch_real_settings` (monkeypatch `QSettings` default path / assert temp folder used).

## Ready-to-paste prompt
```
Do card 57 (docs/tasks/57-render-ui-script.md). Follow CLAUDE.md and the playbook, and use the qa agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/57-render-ui-script.md (not CHANGELOG.md, not the board),
attach the pictures it makes (both themes) to the PR,
and open a PR titled "test: render the real window to PNGs for UI reviews (card 57)".
```
