# 46 · Colour names, palettes per tool and width presets (no Qt)

**Why:** The new colour pop-over (card 47) needs to know which palette a tool uses, what each colour is
called and which widths to offer. Keeping that as plain data outside `gui/` makes it testable without Qt
(design rule: only `gui/` imports Qt).

**Status:** done  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** 40 (same file)  ·  **Roadmap item:** UI revamp

**Story:** As a colour-blind tester, I want every colour swatch to say its name, so that I know which
colour I'm picking without relying on how it looks.

Design: [UI_SPEC §8](../UI_SPEC.md#8-spec-e-colour-and-width-picker) (palette table and rules).

## Acceptance criteria
- [x] Given `PALETTE` and `HIGHLIGHT_PALETTE`, then their hex values and order are unchanged, and `COLOUR_NAMES` names every entry exactly as UI_SPEC §8's table ("Red" … "White", "Highlight yellow" … "Highlight blue")
- [x] Given `colour_name("#E53935")`, then it returns "Red"; a colour not in a palette returns its upper-case hex ("#123ABC"); an invalid colour raises `ValueError`
- [x] Given `palette_for(tool_id)`, then "highlight" gives `HIGHLIGHT_PALETTE`; "box", "ellipse", "line", "arrow", "badge", "text" give `PALETTE`; "select", "redact", "crop" and unknown ids give `()`
- [x] Given `uses_width(tool_id)`, then it is True only for "box", "ellipse", "line", "arrow"
- [x] Given `WIDTH_PRESETS`, then it is `(("Thin", 2), ("Medium", 4), ("Thick", 6), ("Extra thick", 10))`; `width_label(4)` is "Medium" and `width_label(7)` is "7 px"
- [x] Given `snapdoc.colours`, then it still imports nothing from Qt (`tests/test_architecture.py` passes)
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§8 only)
- src/snapdoc/colours.py
- src/snapdoc/gui/tools.py (`default_tools` tool ids and `Style.width` default only)

## Files to change
- src/snapdoc/colours.py
- tests/test_colours.py

## Steps
1. Plain constants and three small functions; reuse `normalise` for validation.
2. Docs: leave USER_GUIDE.md, ARCHITECTURE.md and CLAUDE.md to card 50; put the lines you'd add in your changes note.

## Tests to add
- `tests/test_colours.py`: `test_palettes_unchanged`, `test_every_palette_colour_has_a_name`, `test_colour_name_fallback_and_errors`,
  `test_palette_for_tools` (parametrised), `test_uses_width`, `test_width_presets_and_labels`.

## Ready-to-paste prompt
```
Do card 46 (docs/tasks/46-colour-names-presets.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/46-colour-names-presets.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: colour names, per-tool palettes and width presets (card 46)".
```
