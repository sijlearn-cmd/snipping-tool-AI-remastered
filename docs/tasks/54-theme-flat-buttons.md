# 54 · Theme: flat buttons, menu chevrons, check-box tick, 1 px dividers

role: frontend
depends: —
size: M

**Story:** As a tester, I want buttons, check boxes and dividers to look like the approved mockup, so that SnapDoc
feels like a finished Windows 11 app and I can tell at a glance what is ticked.
**Role:** frontend · **Size:** M · **Depends on:** — · **Roadmap item:** UI revamp (fixes)

**Why:** `theme.py:100` gives every `QToolButton` and `QPushButton` a border and panel fill, so all toolbar and
mark-up buttons look boxed. Menu buttons show Qt's small triangle in the corner. Checked boxes are solid blue
with no ✓ (`theme.py:116-118`). Pane and tool-group dividers are thick bars. Full requirement:
[UI_FIX_REQUIREMENTS.md R1, gaps G1 G2 G4 G7](../UI_FIX_REQUIREMENTS.md#r1-make-the-built-ui-match-the-mockup);
pictures: [today](../design/round7-evidence/today-dark-open.png) vs [mockup](../design/ui-revamp-dark.png).

## Acceptance criteria
- [ ] Given either theme, then every `QToolButton` (command bar, mark-up row, step-list header, settings button) has **no border and a transparent background at rest**; hover = `hover`, pressed = `pressed`, checked = `accent_subtle` with `accent` icon/text (G1)
- [ ] Given a `QPushButton` with `setFlat(True)`, then it looks the same as a flat tool button (`QPushButton:flat` rule), so card 55 can make the zoom buttons flat (G1)
- [ ] Given normal `QPushButton`s (Pass / Fail / Blocked, Choose…, Clear), text fields, combo boxes and check boxes, then they **keep** a visible border (`border` / `border_strong`) (G1)
- [ ] Given the Export button and the Record button, then their own looks (accent fill; recording = `danger_subtle`) are unchanged (G1)
- [ ] Given a tool button with a menu (Capture options, Export ▾), then its arrow is a chevron **beside** the label, not Qt's corner triangle; the ⋯ buttons show **no arrow** (G2)
- [ ] Given a checked check box in either theme, then it shows a ✓ mark with ≥ 3 : 1 contrast against the box fill (`colours.contrast_ratio`) (G4, WCAG SC 1.4.11)
- [ ] Given either theme, then pane dividers draw as 1 px `divider` lines but keep a drag area ≥ 4 px, and the mark-up row's group separators are 1 px `divider` lines (G7)
- [ ] Given a theme switch, then all of the above follow the new theme
- [ ] Focus: keyboard focus still shows the 2 px `focus` ring on tool buttons (WCAG SC 2.4.7)
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; the no-hex guard test passes

## Files to read
- CLAUDE.md, docs/UI_FIX_REQUIREMENTS.md (R1 gaps G1, G2, G4, G7 only), docs/UI_SPEC.md (§6.2 States only)
- src/snapdoc/gui/theme.py
- src/snapdoc/gui/markup_bar.py (the separator helper around line 58 only)
- src/snapdoc/gui/main_window.py (`_style_export_button`, `_style_record_button` only, to keep them working)
- tests/test_theme.py

## Files to change
- src/snapdoc/gui/theme.py (QSS rules; for the ✓, a small `QProxyStyle` that draws it with QPainter is fine: the project keeps no image files, ADR 0003)
- src/snapdoc/gui/markup_bar.py (separator look only)
- tests/test_theme.py

## Steps
1. Write pixel tests first: build a small widget per case, `grab()` it and sample the colour at rest, on a ✓ and on a divider.
2. Change the shared `QPushButton, QToolButton` rule into one rule per kind; add `QPushButton:flat`,
   `QToolButton::menu-indicator` / `::menu-button` and `QSplitter::handle` width rules.
3. Qt style sheets can't do everything (UI_SPEC §6.6). If a rule can't be done in QSS, use the proxy style, and say so in the note.
4. Leave step-list and settings layout alone (cards 55, 56).

## Tests to add
- `tests/test_theme.py`: `test_tool_button_flat_at_rest` (light/dark), `test_tool_button_checked_uses_accent_subtle`,
  `test_push_button_keeps_border`, `test_flat_push_button_matches_tool_button`, `test_menu_button_has_no_corner_triangle`,
  `test_checked_checkbox_shows_tick` (light/dark, contrast ≥ 3), `test_splitter_handle_is_thin_line`.

## Ready-to-paste prompt
```
Do card 54 (docs/tasks/54-theme-flat-buttons.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/54-theme-flat-buttons.md (not CHANGELOG.md, not the board),
attach before/after pictures from scripts/render_ui.py (card 57) in both themes to the PR,
and open a PR titled "fix: flat buttons, menu chevrons, check-box tick and thin dividers (card 54)".
```
