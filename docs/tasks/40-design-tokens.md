# 40 · Design tokens: colours, corners, spacing, type scale

**Why:** Today `theme.py` has 6 colours and no hover, disabled, focus or status colours, no text sizes and
no corner or spacing values, so every panel improvises. Four colour pairs fail WCAG AA (UI_SPEC §3).
Every later card in this round builds on these tokens.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** M  ·  **Depends on:** —  ·  **Roadmap item:** UI revamp

**Story:** As a tester, I want SnapDoc's colours, corners and text sizes to match Windows 11 and stay
readable in light and dark, so that the app looks professional and is comfortable over long sessions.

Design: [UI_SPEC §6](../UI_SPEC.md#6-spec-c-theme-guithemepy) and [ADR 0003](../adr/0003-ui-design-system.md).

## Acceptance criteria
- [ ] Given `theme.LIGHT` and `theme.DARK`, when compared, then both have the same keys: every token in UI_SPEC §6.1 with exactly those hex values, and the old names (`window`, `panel`, `text`, `muted`, `accent`, `border`) still exist
- [ ] Given `colours.contrast_ratio("#000000", "#ffffff")`, then it is 21.0; `("#777777", "#ffffff")` rounds to 4.48; a colour against itself is 1.0; swapping the two arguments gives the same value; `"nonsense"` raises `ValueError`
- [ ] Given each pair UI_SPEC §6.1 lists a contrast for (`text`, `muted`, `accent` on `window` and `panel`; white on `accent_fill`; `accent` on `accent_subtle`; `success`, `danger`, `warning` on `panel`; `danger` on `danger_subtle`), when checked in both themes, then each is ≥ 4.5 : 1, and `border_strong` on `panel` and `focus` on `window` are ≥ 3 : 1
- [ ] Given `theme.RADIUS`, `theme.SPACING` and `theme.TYPE_SCALE`, then they hold UI_SPEC §6.3-6.5: control 4 / overlay 8; 4, 8, 12, 16, 24; caption 12 px/400, body 14/400, body_strong 14/600, subtitle 20/600
- [ ] Given `stylesheet("light")` and `stylesheet("dark")`, then no `$` placeholder is left, buttons and inputs use the 4 px radius, menus and group boxes 8 px, `:hover`/`:pressed`/`:checked`/`:disabled` use `hover`/`pressed`/`accent_subtle`+`accent`/`text_disabled`, and inputs show a 2 px `accent` bottom edge on focus
- [ ] Given a QLabel, when `theme.set_role(label, "caption")` runs, then its `role` property is `"caption"` and the style is re-applied at once; roles `caption`, `body_strong`, `subtitle` and `danger` exist; an unknown role raises `ValueError`
- [ ] Given a QPushButton with property `status="pass"` (or `fail`, `blocked`) that is checked, then the style sheet colours its text and 1 px border with `success` (or `danger`, `warning`), not the accent fill (card 45 sets the property)
- [ ] Given `apply_theme(app, "dark")`, then `theme.current_tokens()` returns `DARK` (later cards read colours from here), and the app font's families start with "Segoe UI Variable Text", "Segoe UI" and its pixel size is 14
- [ ] Given the existing theme tests in `tests/test_gui.py` (`test_apply_theme_sets_stylesheet`, `test_theme_button_cycles_and_is_remembered`), then they pass unchanged
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; `theme.py` stays under 300 lines

## Files to read
- CLAUDE.md, docs/adr/0003-ui-design-system.md
- docs/UI_SPEC.md (§3 rows A6-A10 and §6 only)
- src/snapdoc/gui/theme.py
- src/snapdoc/colours.py (`normalise` only)
- src/snapdoc/gui/app.py (the `apply_theme` call only)
- tests/test_gui.py (the two theme tests near line 256 only)

## Files to change
- src/snapdoc/colours.py (`contrast_ratio(a, b)`: WCAG 2.x relative luminance; no Qt)
- src/snapdoc/gui/theme.py (tokens, `RADIUS`, `SPACING`, `TYPE_SCALE`, `FONT_FAMILIES`, QSS, `set_role`, `current_tokens`, app font)
- tests/test_theme.py (new)
- tests/test_colours.py

## Steps
1. `contrast_ratio` first, with its tests (the formula is in WCAG's definition of "relative luminance"; cite it in the docstring).
2. Token dicts: one comment per token naming its Fluent 2 alias (copy from UI_SPEC §6.1), so the next person can look it up.
3. QSS: keep the single `Template`; substitute colour tokens **and** radius/spacing values (e.g. `$radius_control`). Qt style sheets have no shadows or transitions: don't try.
4. `set_role`: `widget.setProperty("role", name)`, then `widget.style().unpolish(widget)` and `polish(widget)`; QSS rules like `QLabel[role="caption"] { font-size: 12px; color: $muted; }`.
5. Focus ring: 2 px `focus` on `QToolButton:focus` / `QPushButton:focus`. Cards 42, 43 and 45 give their buttons `Qt.TabFocus`, so a mouse click doesn't leave a ring.
6. App font: `QFont.setFamilies(FONT_FAMILIES)` + `setPixelSize(14)` inside `apply_theme`.
7. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_colours.py`: `test_contrast_ratio_known_values`, `test_contrast_ratio_is_symmetric_and_validates`.
- `tests/test_theme.py`: `test_light_and_dark_have_same_tokens`, `test_token_values_match_spec` (a dict copied from §6.1),
  `test_text_pairs_meet_wcag_aa` (parametrised over pairs and themes), `test_scales_match_spec`,
  `test_stylesheet_has_no_placeholders_and_uses_radii`, `test_set_role_sets_property_and_rejects_unknown`,
  `test_apply_theme_sets_current_tokens_and_font`.

## Ready-to-paste prompt
```
Do card 40 (docs/tasks/40-design-tokens.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/40-design-tokens.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: design tokens for colours, corners, spacing and text (card 40)".
```
