# 109 · Caption wording for a clicked control (no Qt)

role: backend
depends: —
size: S

**Story:** As a tester, I want SnapDoc to turn "button named Add to Cart" into the caption *Click "Add to Cart"*, so that every step reads like a test step.
**Role:** backend · **Size:** S · **Depends on:** — · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [UI_MAKEOVER_2026-12-12.md](../UI_MAKEOVER_2026-12-12.md) §3 and [ADR 0006](../adr/0006-captions-from-ui-automation.md) decisions 1-3. This card is pure logic: it works on any OS and needs no Windows code.

**How (our own choice; the developer may change details, not the criteria):**
- New `src/snapdoc/ui_element.py` (data only, no Qt): a frozen dataclass `ElementInfo(name: str, kind: str, container_name: str = "", container_kind: str = "", is_password: bool = False, checked: bool | None = None)`. `kind` is one of the names in `KINDS` (`button`, `link`, `drop-down`, `list item`, `menu item`, `menu`, `tab`, `check box`, `option button`, `text box`, `other`).
- In `captioning.py`: `CLICK_WORDING` maps kind → template (data, like the table in §3); `click_caption(el: ElementInfo | None) -> str` and `focus_caption(el: ElementInfo | None) -> str`. No name → `click_caption` returns "Click here", `focus_caption` returns "".
- Names are tidied: whitespace joined, trimmed to `MAX_CAPTION` (80) with "…", straight quotes replaced by “ ”.
- Privacy: if the name matches any detector in `sensitive.DETECTORS`, or `is_password` is true, the name is dropped and the kind is used ("Click the link", "Click in the password box").
- Leave `suggest_caption` in place; cards 113 and 114 stop calling it.

## Acceptance criteria
- [x] Given `ElementInfo("Add to Cart", "button")`, then `click_caption` returns `Click “Add to Cart”`.
- [x] Given a drop-down named "Size", then `Open the “Size” drop-down`; given list item "Large" in container "Size", then `Select “Large” from “Size”`.
- [x] Given each row of the table in UI_MAKEOVER §3, then the caption matches it (one parametrised test).
- [x] Given a check box with `checked=True` before the click, then the caption starts with "Untick".
- [x] Given a link named "jane@example.com", then the caption is "Click the link" (the email never appears).
- [x] Given a password text box named "Password", then the caption is "Click in the password box".
- [x] Given `None` or an element with an empty name, then `click_caption` is "Click here" and `focus_caption` is "".
- [x] Given a 200-character name, then the caption is at most 80 characters and ends with "…".
- [x] `ui_element.py` and `captioning.py` import no Qt (the architecture test passes).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/captioning.py
- src/snapdoc/sensitive.py (`DETECTORS` and how a detector is called only)

## Files to change
- src/snapdoc/ui_element.py (new)
- src/snapdoc/captioning.py
- tests/test_captioning.py

## Tests to add
- `tests/test_captioning.py`: `test_button_caption`, `test_dropdown_and_list_item`, `test_wording_table` (parametrised over §3), `test_untick_when_checked`, `test_sensitive_name_dropped`, `test_password_box`, `test_no_name_fallbacks`, `test_long_name_trimmed`.

## Ready-to-paste prompt
```
Do card 109 (docs/tasks/109-click-caption-wording.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/109-click-caption-wording.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: caption wording for a clicked control (card 109)".
```
