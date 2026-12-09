# 91 · Docs for Round 10 (modern feel)

role: docs
depends: 74-90
size: S

**Story:** As a tester and as a future developer, I want the guides to match the new hotkeys, Export dialog, quick card and mini mode, so that nobody follows instructions for a panel that no longer exists.
**Role:** docs · **Size:** S · **Depends on:** 74-90 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, all of Round 10)

**Why:** Round 10 moves the report settings, adds new windows and changes the keys. Same role as card 72 for Round 9.

**How (our own choice; the developer may change details, not the criteria):**
- `docs/USER_GUIDE.md`: Shortcuts dialog and presets, the clash warning, the Export dialog (where the settings went), the header strip, the quick card, mini mode, first-run tips; update the shortcuts table.
- `docs/ARCHITECTURE.md`: rewrite the "Add a report setting" recipe (`ReportForm`, not `SettingsPanel`), add "Add a hotkey action" (`hotkeys.ACTIONS`, presets, both flows) and note `hotkey_win.py` / `backdrop.py` as Windows-only modules.
- `docs/UI_SPEC.md`: the Mica line (224, 318), the layout without the side panel, the step header.
- Remove any *(coming soon)* note that Round 10 made true.

## Acceptance criteria
- [ ] Given USER_GUIDE.md, then every Round 10 feature has a short how-to and no text mentions the old Report settings panel.
- [ ] Given ARCHITECTURE.md, then the "Add a report setting" recipe names only files that exist, and an "Add a hotkey action" recipe exists.
- [ ] Given UI_SPEC.md, then it no longer says Mica is out of scope.
- [ ] Given `grep -rn settings_panel docs/ CLAUDE.md`, then nothing is found.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/USER_GUIDE.md
- docs/ARCHITECTURE.md (Recipes)
- docs/UI_SPEC.md (layout and "not now" parts)
- changes/7*.md, changes/8*.md, changes/9*.md (the Round 10 notes)

## Files to change
- docs/USER_GUIDE.md
- docs/ARCHITECTURE.md
- docs/UI_SPEC.md

## Tests to add
- None (docs). Run the full checks anyway.

## Ready-to-paste prompt
```
Do card 91 (docs/tasks/91-modern-feel-docs.md). Follow CLAUDE.md and the playbook, and use the docs agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/91-modern-feel-docs.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: Round 10 guides (card 91)".
```
