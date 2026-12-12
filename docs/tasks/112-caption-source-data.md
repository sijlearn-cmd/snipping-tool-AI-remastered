# 112 · Remember where a caption came from (session only, never exported)

role: backend
depends: —
size: S

**Story:** As a tester, I want SnapDoc to remember which control a caption was written from, so that I can check it later, without that detail ever leaving my PC in a report.
**Role:** backend · **Size:** S · **Depends on:** — · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [ADR 0006](../adr/0006-captions-from-ui-automation.md) decision 3. Exporters read only named `Step.extra` keys (**Confirmed**, `export/common.py`, `export/json_export.py`), so a new key stays out of reports as long as no exporter reads it; this card adds a test that proves it.

**How (our own choice; the developer may change details, not the criteria):**
- `model.py`: `CAPTION_SOURCE_KEY = "caption_source"`; the value is `{"kind": str, "name": str}`.
- `document.py`: `add_image(img, caption="", source: dict | None = None)` stores the source when given; `set_caption` removes it when the new caption differs from the stored one (the tester took over); `caption_source(step_id) -> dict | None`.
- Undo/redo and duplicate keep or copy the key like other extras.

## Acceptance criteria
- [x] Given `add_image(img, "Click “Add to Cart”", {"kind": "button", "name": "Add to Cart"})`, then `caption_source` returns that dict and session.json round-trips it.
- [x] Given the tester changes the caption, then `caption_source` returns None.
- [x] Given `set_caption` with the same text, then the source stays.
- [x] Given a step with a caption source, when it is exported to Word, PDF, HTML, Markdown and JSON, then the name "Add to Cart" appears only where the caption shows it and the words "caption_source" appear in no export.
- [x] Given a version-2 session.json without the key, then it loads and `caption_source` is None.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/ARCHITECTURE.md ("Add a per-step field" recipe only)
- src/snapdoc/model.py (`Step`, `STEP_NOTE_KEYS` only)
- src/snapdoc/document.py (`add_image`, `set_caption`, `set_note` only)

## Files to change
- src/snapdoc/model.py
- src/snapdoc/document.py
- tests/test_document.py
- tests/test_export_privacy.py (new: the "never exported" test, run over every format)

## Tests to add
- `tests/test_document.py`: `test_caption_source_stored_and_saved`, `test_edit_clears_caption_source`, `test_same_caption_keeps_source`, `test_old_session_without_source`.
- `tests/test_export_privacy.py`: `test_caption_source_never_exported` (parametrised over all five formats).

## Ready-to-paste prompt
```
Do card 112 (docs/tasks/112-caption-source-data.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/112-caption-source-data.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: remember where a caption came from (card 112)".
```
