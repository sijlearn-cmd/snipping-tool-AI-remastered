# 110 · Read the clicked or focused control on Windows (UI Automation)

role: backend
depends: 109
size: M

**Story:** As a tester on Windows, I want SnapDoc to find out which control is under my click or has the keyboard focus, so that it can write the caption for me.
**Role:** backend · **Size:** M · **Depends on:** 109 · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [ADR 0006](../adr/0006-captions-from-ui-automation.md) decisions 1, 3, 4. Windows-only code, like `window_info.py`: it does nothing elsewhere and the tests fake Windows.

**How (our own choice; the developer may change details, not the criteria):**
- New `src/snapdoc/element_info.py` (no Qt): `element_at(x, y, timeout_s=0.3) -> ElementInfo | None` and `focused_element(timeout_s=0.3) -> ElementInfo | None`. Both return None off Windows, on any error, and past the time budget; they never raise.
- Windows: `comtypes.client.CreateObject` for `CUIAutomation` (wrapper from `GetModule("UIAutomationCore.dll")`), `ElementFromPoint` / `GetFocusedElement`, then read `CurrentName`, `CurrentControlType`, `CurrentIsPassword`, and the toggle state for check boxes. Walk up at most 3 parents (`ControlViewWalker`) to fill `container_name` / `container_kind` for a list item, menu item or tab. Map UIA control type ids to `ui_element.KINDS` in one dict (data).
- Each call runs on its own short-lived thread with COM initialised on it (`CoInitializeEx`), joined with the timeout, so a slow app can't freeze SnapDoc.
- Never read `Value` / text pattern contents: only name, type, password flag, toggle state.
- `pyproject.toml`: add `"comtypes>=1.4; sys_platform == 'win32'"` to `dependencies`.
- New `scripts/uia_probe.py` for the owner: `python scripts/uia_probe.py` prints, for 10 clicks (pynput mouse listener), the `ElementInfo` and the caption `captioning.click_caption` would write, then exits. It prints nothing typed.

## Acceptance criteria
- [ ] Given `sys.platform` is not "win32", then both functions return None without importing comtypes.
- [ ] Given a fake UIA layer that returns a button named "Add to Cart", then `element_at` returns `ElementInfo("Add to Cart", "button")`.
- [ ] Given a fake list item "Large" whose parent's parent is a combo box "Size", then `container_name` is "Size" and `container_kind` is "drop-down".
- [ ] Given a fake element that is a password box, then `is_password` is True and the name is never read past the flag.
- [ ] Given a fake UIA call that takes 1 s, then `element_at` returns None in under 0.5 s.
- [ ] Given a fake UIA call that raises (`UIA_E_ELEMENTNOTAVAILABLE`), then the result is None.
- [ ] Given `scripts/uia_probe.py --help`, then it explains what it prints and that it reads no typed text.
- [ ] The architecture test passes (no Qt import); ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.
- [ ] Owner check (not CI): the owner runs `python scripts/uia_probe.py` on Windows, clicks a button, a drop-down and a text box in Chrome or Edge and in one desktop app, and posts the output on the PR.

## Files to read
- CLAUDE.md
- docs/adr/0006-captions-from-ui-automation.md
- src/snapdoc/window_info.py (pattern for Windows-only code and its fake)
- src/snapdoc/ui_element.py
- tests/test_window_info.py (how the Windows calls are faked)

## Files to change
- src/snapdoc/element_info.py (new)
- pyproject.toml
- scripts/uia_probe.py (new)
- tests/test_element_info.py (new)

## Tests to add
- `tests/test_element_info.py`: `test_none_off_windows`, `test_button_from_fake_uia`, `test_list_item_container`, `test_password_flag`, `test_timeout_returns_none`, `test_uia_error_returns_none`, `test_probe_help`.

## Ready-to-paste prompt
```
Do card 110 (docs/tasks/110-read-clicked-control.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/110-read-clicked-control.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: read the clicked or focused control on Windows (card 110)".
```
