## Changelog
- **Colour guard:** a test now fails when a GUI file hard-codes a colour outside `gui/theme.py`; the recording indicator and logo warning use the theme's `danger` role, and the colour pop-over swatch falls back to `PALETTE[0]`.

## Learning
Guarding a design rule with a test (card 49)
A test can read source code as a tree (`ast`) and check string literals while ignoring docstrings and comments. It keeps the "colours live only in theme.py" rule from drifting back.

### Notes for card 50 (docs)
- CLAUDE.md "Gotchas": `tests/test_architecture.py` fails on any `#abc` / `#aabbcc` string literal in `gui/` outside `theme.py`, apart from `COLOUR_ALLOW_LIST` (`step_editor.py` crop dashes, `tools.py` Style defaults); use `theme.set_role` or a theme token.
- Extra file changed beyond the card's first list: `gui/colour_popover.py` (fallback `"#000000"` became `PALETTE[0]`).
