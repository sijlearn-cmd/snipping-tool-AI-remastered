# 90 · First-run tips strip

role: frontend
depends: 83, 74
size: S

**Story:** As a first-time tester, I want three short tips when I open SnapDoc, so that I know how to capture, caption and export without reading the guide.
**Role:** frontend · **Size:** S · **Depends on:** 83, 74 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U8)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U8. Depends on 83 because both change `step_editor.py`, and on 74 for the current region key.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/gui/first_run.py`: `FirstRunTips(QWidget)`, a thin strip at the top of the editor with three tips ("1 Capture: press F10 (or your region key) …", "2 Caption and result …", "3 Export …") and a **Got it** button. It shows until dismissed (QSettings `ui/first_run_done`). The capture tip names the current region key (`hotkeys.load`). `StepEditor` adds it in one line.

## Acceptance criteria
- [ ] Given a fresh QSettings, when the window opens, then the strip shows three tips.
- [ ] Given **Got it**, then the strip hides and stays hidden after a restart (same QSettings).
- [ ] Given the region key saved as Ctrl+Shift+2, then the capture tip names Ctrl+Shift+2.
- [ ] Given both themes, then the strip uses theme tokens (colour-guard green).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_editor.py (`__init__` layout only)
- src/snapdoc/hotkeys.py (`load` only)

## Files to change
- src/snapdoc/gui/first_run.py (new)
- src/snapdoc/gui/step_editor.py (one line)
- tests/test_first_run.py (new)

## Tests to add
- `tests/test_first_run.py`: `test_shows_on_first_run`, `test_dismiss_persists`, `test_tip_names_region_key`, `test_tokens_only`

## Ready-to-paste prompt
```
Do card 90 (docs/tasks/90-first-run-tips.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/90-first-run-tips.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: first-run tips (card 90)".
```
