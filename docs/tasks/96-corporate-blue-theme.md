# 96 · "Navy and sky" app theme

role: frontend
depends: —
size: S

**Story:** As a tester at a company with a blue brand (our example: Spectrum), I want a theme in the company's navy and blue, so that SnapDoc looks like one of our own tools next to the rest of our software.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 2)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §2 (colour research and contrast table). The bright Spectrum blue `#0099D8` fails WCAG AA for white button text (3.2 : 1), so the light theme uses the darker logo blue `#0076BC` (4.9 : 1) for the Export button and accents, and navy `#003057` for pressed states.

**Owner decision (2026-12-10):** the theme is called **"Navy and sky"**, a generic name so SnapDoc can be shared outside any one company. The colours come from the Spectrum research; no Spectrum name or logo appears in the app (testers add their own logo with the report logo setting).

**How (our own choice; the developer may change details, not the criteria):**
- `gui/theme.py`: a new token set `NAVY_SKY` with the **same keys** as `LIGHT` (the existing test checks key parity), added to `THEMES` as `"navy_sky"` and to `label()`. The More ▸ Theme menu is built from `THEMES`, so it appears without other changes. Light base, so most neutrals stay as `LIGHT`.
- Starting values (check each with `colours.contrast_ratio` in a test):

  | Token | Value | Why |
  |---|---|---|
  | `accent`, `accent_fill` | `#0076BC` | logo blue; white text 4.9 : 1 |
  | `accent_fill_hover` | `#00629D` | one step darker |
  | `accent_fill_pressed` | `#003057` | Spectrum navy |
  | `accent_subtle` | `#E6F4FB` | checked-tool background; `accent` on it ≥ 4.3 (icons need 3) |
  | `window` | `#F7F9FB` | cool grey so the blue reads as brand, not as default Windows |
  | `border` | `#B9C3CD` | decorative |
  | `muted` | `#5C5D60` | darker than the logo grey `#77787B` (4.4, fails text); 6.6 : 1 |
  | `focus` | `#003057` | navy focus ring, 13.5 : 1 on white |
- The toolbar "cycle theme" order (`THEMES`) becomes light → dark → navy_sky → system.
- No hex colour outside `theme.py` (guard test in `tests/test_architecture.py`).

## Acceptance criteria
- [x] Given More ▸ Theme, then "Navy and sky" is listed; when chosen, then the Export button is `#0076BC` with white text and the choice is remembered after a restart.
- [x] Given the `NAVY_SKY` tokens, then they have exactly the same keys as `LIGHT` and `DARK`.
- [x] Given every text token on `panel` and `window`, then contrast ≥ 4.5 : 1; `on_accent` on `accent_fill` ≥ 4.5 : 1; `border_strong` and `focus` ≥ 3 : 1 (WCAG 2.2 SC 1.4.3 and 1.4.11).
- [x] Error case: given a saved theme name that no longer exists, then the app falls back to Light (existing `saved_theme` rule still holds).
- [x] docs/UI_SPEC.md §6.1 gets a short "Navy and sky" column or table with the values and ratios.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/OWNER_FEEDBACK_2026-12-10.md (§2 only)
- src/snapdoc/gui/theme.py (`THEMES`, `LIGHT`, `tokens`, `label`, `saved_theme`)
- src/snapdoc/colours.py (`contrast_ratio` only)

## Files to change
- src/snapdoc/gui/theme.py
- tests/test_theme.py
- docs/UI_SPEC.md (§6.1 only)

## Tests to add
- `tests/test_theme.py`: `test_navy_sky_same_keys`, `test_navy_sky_contrast`, `test_navy_sky_in_menu_and_saved`, `test_unknown_theme_falls_back`.

## Ready-to-paste prompt
```
Do card 96 (docs/tasks/96-corporate-blue-theme.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/96-corporate-blue-theme.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Navy and sky app theme (card 96)".
```
