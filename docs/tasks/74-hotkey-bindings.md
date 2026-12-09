# 74 · Hotkey bindings, presets and a clash check (no Qt)

role: backend
depends: —
size: S

**Story:** As a tester whose app under test uses F10 and F11, I want SnapDoc's capture keys to be data I can change, with ready-made presets, so that the keys stop fighting the app I'm testing.
**Role:** backend · **Size:** S · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G1. Today the keys are written into `capture_flow.py` and `recorder_flow.py`. Owner's answer (§8 #2): keep the F-keys as the default, offer presets and a conflict check. This card is pure logic, so the Windows module (76), the capture flows (77) and the Shortcuts dialog (78) all share one table.

**How (our own choice; the developer may change details, not the criteria):**
New `src/snapdoc/hotkeys.py` (no Qt, no pynput):
- `ACTIONS`: ordered dict of action id → label: `full` "Full screen", `region` "Region", `repeat_region` "Repeat region", `window` "Window", `record` "Start or stop recording".
- `PRESETS`: `fkeys` (default: F9, F10, Shift+F10, F11, F8), `printscreen` (Print, Shift+Print, Ctrl+Shift+Print, Alt+Print, Ctrl+Print), `ctrl_shift_digits` (Ctrl+Shift+1…5). Keys are strings in Qt's portable text form (`"Shift+F10"`), so `QKeySequence(text)` reads them in the GUI.
- `parse(text) -> Hotkey | None` (modifiers + key, normalised order, None for junk) and `Hotkey.text`.
- `duplicates(bindings) -> list[tuple[str, str]]`: two actions on the same key.
- `windows_warning(hotkey) -> str | None`: keys Windows itself gives a meaning (F10 menu bar, Shift+F10 context menu, F11 full screen in browsers, Alt+F4…) → a plain sentence, e.g. "Shift+F10 also opens the context menu in most apps." **[Standard: Microsoft's Windows keyboard shortcuts]**.
- `to_pynput(hotkey) -> str` (e.g. `"<shift>+<f10>"`) for the non-Windows fallback.
- `load(values: Mapping[str, str]) -> dict[str, Hotkey]` / `dump(bindings) -> dict[str, str]` for QSettings keys `hotkeys/<action>`; missing or broken values fall back to the `fkeys` preset.

## Acceptance criteria
- [ ] Given no saved keys, when `load({})` runs, then every action gets its F-key default (F9 full, F10 region, Shift+F10 repeat, F11 window, F8 record).
- [ ] Given the `printscreen` preset, then every action has a key and no two actions share one.
- [ ] Given `"shift+f10"`, `"Shift+F10"` and `"F10+Shift"`, when parsed, then all three give the same `Hotkey` with text `"Shift+F10"`; given `"Ctrl+"` or `""`, then `parse` returns None.
- [ ] Given region and window both on F10, when `duplicates` runs, then it returns that pair.
- [ ] Given Shift+F10, when `windows_warning` runs, then it names the context menu; given Ctrl+Shift+3, then it returns None.
- [ ] Given a saved value that doesn't parse, when `load` runs, then that action falls back to its default and the others keep their saved keys.
- [ ] Given Shift+F10, then `to_pynput` returns `"<shift>+<f10>"`.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/capture_flow.py (`setup_hotkeys` only)
- src/snapdoc/gui/recorder_flow.py (`setup_hotkey` only)

## Files to change
- src/snapdoc/hotkeys.py (new)
- tests/test_hotkeys.py (new)

## Tests to add
- `tests/test_hotkeys.py`: `test_defaults_are_fkeys`, `test_presets_complete_and_unique`, `test_parse_normalises`, `test_parse_rejects_junk`, `test_duplicates`, `test_windows_warning`, `test_load_falls_back_per_action`, `test_to_pynput`

## Ready-to-paste prompt
```
Do card 74 (docs/tasks/74-hotkey-bindings.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/74-hotkey-bindings.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: hotkey bindings and presets (card 74)".
```
