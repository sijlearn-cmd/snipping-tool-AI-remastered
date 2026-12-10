# 85 · Toolbar shows icons when labels don't fit

role: frontend
depends: —
size: S

**Story:** As a tester on a small screen, I want the toolbar to switch to icons with tooltips when there isn't room, so that I never see cut-off words like "Full…reen".
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U1 **[Best practice: Microsoft Fluent command bar overflow]**. Check on Windows (Segoe UI Variable is wider than the Linux fallback font).

**How (our own choice; the developer may change details, not the criteria):**
In `gui/actions.py`, add `fit_labels(toolbar)` (or an event filter that `build_toolbar` installs): on resize, if the buttons' text-beside-icon width is more than the toolbar width, switch the `text_beside` buttons to icon only; switch back when there is room again (with a small margin so it doesn't flicker). The Export split button keeps its label longest (it's the accent). Tooltips already name the action and key. No change to `main_window.py`.

## Acceptance criteria
- [x] Given the window 1600 px wide, then the capture buttons show icon and label.
- [x] Given the window 900 px wide, then they show icons only, and every icon-only button has a non-empty tooltip.
- [x] Given the window widened back to 1600 px, then the labels come back.
- [x] Given 900 px, then the Export button still shows its label (or is the last to lose it).
- [x] Given no label is ever drawn cut off: at any width from 800 to 1800 px (step 100), each visible button's text fits its button (`fontMetrics().horizontalAdvance` ≤ button width).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/actions.py
- src/snapdoc/gui/main_window.py (`_build_toolbar` only)

## Files to change
- src/snapdoc/gui/actions.py
- tests/test_actions.py

## Tests to add
- `tests/test_actions.py`: `test_wide_shows_labels`, `test_narrow_icons_only_with_tooltips`, `test_labels_return`, `test_export_keeps_label`, `test_no_cut_labels_across_widths`

## Ready-to-paste prompt
```
Do card 85 (docs/tasks/85-toolbar-fit.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/85-toolbar-fit.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: toolbar switches to icons when narrow (card 85)".
```
