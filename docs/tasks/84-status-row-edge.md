# 84 · Result colour on the step-list rows

role: frontend
depends: —
size: S

**Story:** As a tester, I want each step row to show its result as a coloured edge, so that I can spot the failed steps in a long list at a glance.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U6)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U6. The list already paints a small status dot (`STATUS_TOKENS`); an edge is easier to see.

**How (our own choice; the developer may change details, not the criteria):**
In `step_list.py`'s row delegate `paint`, draw a 3 px bar on the row's left edge in the status token (`success` / `danger` / `warning`); no bar when there is no status. Keep the dot (it carries the meaning for people who can't tell the colours apart) and give the row an accessible text that names the result.

## Acceptance criteria
- [x] Given a step marked Fail, when the list paints, then the row's left 3 px are the theme's `danger` colour (sample the pixel in a grab).
- [x] Given a step with no result, then the edge is the normal row background.
- [x] Given a theme switch, then the edge uses the new theme's colour on the next paint.
- [x] Given a Fail row, then its accessible text includes "Fail".
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/step_list.py (the delegate's `paint`, `STATUS_TOKENS`)

## Files to change
- src/snapdoc/gui/step_list.py
- tests/test_step_list.py

## Tests to add
- `tests/test_step_list.py`: `test_fail_row_has_danger_edge`, `test_no_status_no_edge`, `test_edge_follows_theme`, `test_row_accessible_text`

## Ready-to-paste prompt
```
Do card 84 (docs/tasks/84-status-row-edge.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/84-status-row-edge.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: result colour on step-list rows (card 84)".
```
