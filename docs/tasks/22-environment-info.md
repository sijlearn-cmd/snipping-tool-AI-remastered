# 22 · Environment info block in the report

**Why:** Reproducibility: which OS, screen size and app version produced the evidence.

**Size:** S  ·  **Depends on:** card 04

## Files to read
- CLAUDE.md
- core/export/__init__.py — `_info_rows`
- core/settings.py

## Files to change
- core/env_info.py (new: collect OS, Python, screen resolution(s), SnapDoc version, hostname optional)
- core/settings.py (`include_env_info: bool = True`)
- core/export/__init__.py (add rows)
- tests/test_env_info.py

## Steps
1. Collect with `platform` and `core.capture` monitor sizes; no personal data by default (hostname/user off unless a setting enables them).
2. Add `__version__ = "0.2.0"` in core/__init__.py.
3. Settings checkbox 'Add environment details' (one line in gui/settings_panel.py is fine).

## Acceptance criteria
- [ ] Cover table shows OS, screen size, SnapDoc version
- [ ] Turning the setting off removes them
- [ ] No hostname/user unless enabled
- [ ] `pytest -q` passes

## Tests to add
- Unit tests with monkeypatched `platform` values; row order stable.

## Ready-to-paste prompt
```
Work on docs/tasks/22-environment-info.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 22: Environment info block in the report".
```
