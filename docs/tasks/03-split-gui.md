# 03 · Split app.py into gui/ modules (no behaviour change)

**Why:** app.py is 650+ lines; small modules let each later card read only the widget it touches.

**Size:** M  ·  **Depends on:** card 02

## Files to read
- CLAUDE.md
- app.py (outline first: `grep -n "^\s*\(class\|def\) " app.py`)

## Files to change
- gui/__init__.py, gui/region_selector.py (RegionSelector), gui/preview.py (Preview, pil_to_pixmap)
- gui/step_list.py (StepList)
- gui/main_window.py (MainWindow, HotkeyBridge, safe_filename, constants)
- app.py (becomes ~15 lines: imports MainWindow and runs main())

## Steps
1. Cut and paste each class into its module with the imports it needs; no renames, no logic changes.
2. Put `APP_NAME`, `BASE_DIR`, `THUMB` in gui/main_window.py (or gui/constants.py if two modules need them).
3. Keep `python app.py` and both launchers working.
4. Add a smoke test that imports every gui module and builds MainWindow with `QT_QPA_PLATFORM=offscreen` (point BASE_DIR at tmp_path with monkeypatch).

## Acceptance criteria
- [ ] `python app.py` opens the same window with the same toolbar
- [ ] app.py is under 30 lines
- [ ] Each gui module is under 350 lines
- [ ] All tests pass
- [ ] `pytest -q` passes

## Tests to add
- tests/test_gui_smoke.py: MainWindow constructs; adding a PIL image via `add_image` adds one list row.

## Ready-to-paste prompt
```
Work on docs/tasks/03-split-gui.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 03: Split app.py into gui/ modules (no behaviour change)".
```
