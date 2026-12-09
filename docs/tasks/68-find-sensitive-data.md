# 68 · "Find sensitive data" in the editor

role: frontend
depends: 64, 65, 66
size: M

**Story:** As a tester, I want one command that outlines every email, phone number, card number and secret on the
current step and lets me accept them as redactions, so that evidence is safe to share in seconds.
**Role:** frontend · **Size:** M · **Depends on:** 64, 65, 66 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G4. Snagit's Smart Redact covers data without asking;
SnapDoc proposes and the tester decides.

## Acceptance criteria
- [x] Given a step showing an email (fake engine in tests), when the tester picks **Find sensitive data** in the mark-up
      row's ⋯ menu, then text recognition runs off the UI thread (the window keeps responding; the status bar says
      "Looking for sensitive data…"), and each finding shows as a dashed outline with its label ("Email").
- [x] Given proposals on screen, then a bar above the preview reads "Sensitive data: 3 of 3 selected" with
      **Redact selected** and **Dismiss**; any active mark-up tool is put down, and clicking a proposal toggles it
      (selected = dashed outline in the theme's `warning` colour; dropped = faint outline).
- [x] Given 2 of 3 selected, when **Redact selected**, then 2 black Redact marks are added in **one** undo step, the session
      autosaves, and the bar and outlines go away. **Dismiss** removes them with no change to the step.
- [x] Given no findings, then the status bar says "No sensitive data found on this step" and nothing else changes.
- [x] Given text recognition isn't available, then the status bar says "Text recognition isn't installed" (card 69 adds the
      download prompt) and nothing else happens.
- [x] Given proposals are showing, when the tester selects another step, then the proposals are dropped.
- [x] Text recognition runs on `render_step(step, apply_operations=False)`, so redactions already on the step are applied
      and boxes are in the original screenshot's pixels.
- [x] Outline and bar colours come from theme tokens (the colour-guard test stays green); finding text is never written to
      the session, the log or an export.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md (Layers; "Add a mark-up tool key" for how the mark-up row is wired)
- src/snapdoc/redaction_review.py, src/snapdoc/ocr.py (public functions only)
- src/snapdoc/gui/preview.py (`paintEvent`, `to_widget`, `to_image`, `mousePressEvent`)
- src/snapdoc/gui/step_editor.py (`__init__`, `set_step`)
- src/snapdoc/gui/markup_bar.py (the ⋯ menu only)

## Files to change
- src/snapdoc/gui/redaction_flow.py (new: the worker thread, the `Review`, the bar, the menu action)
- src/snapdoc/gui/preview.py (`set_overlay(items)` to paint proposals; `overlayClicked(int)` signal)
- src/snapdoc/gui/step_editor.py (create the flow, add the bar above the preview)
- tests/test_redaction_flow.py (new)

## Steps
1. Use `QThreadPool` + a `QRunnable` (or a `QThread` worker) that emits the boxes back through a signal; never touch widgets
   from the worker.
2. The flow adds its action to the existing ⋯ menu (`markup_bar.more_btn.menu()`), so `markup_bar.py` needn't change.
3. GUI tests: no modal dialogs (CLAUDE.md gotcha); wait for the worker with `qtbot.waitSignal`.

## Tests to add
- `tests/test_redaction_flow.py`: `test_find_shows_proposals`, `test_toggle_and_redact_selected_single_undo`, `test_dismiss`,
  `test_no_findings_message`, `test_unavailable_message`, `test_step_change_drops_proposals`, `test_uses_unoperated_render`

## Ready-to-paste prompt
```
Do card 68 (docs/tasks/68-find-sensitive-data.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/68-find-sensitive-data.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: find sensitive data and redact it (card 68)".
```
