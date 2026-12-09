# 69 · Offer the text-recognition download when it's missing

role: frontend
depends: 67, 68
size: S

**Story:** As a tester, I want SnapDoc to offer the text-recognition download the first time I need it, showing its size
and where it comes from, so that I can switch it on in one click and know what the network is used for.
**Role:** frontend · **Size:** S · **Depends on:** 67, 68 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

If card 67 was marked "not needed" (the ADR ships everything in the installer), this card only replaces the
"isn't installed" message with a short explanation; skip the download criteria.

## Acceptance criteria
- [ ] `src/snapdoc/gui/ocr_setup.py`: `ensure_ocr(parent) -> bool`. If `ocr.available()`, it returns True at once.
- [ ] Given text recognition is missing, when `ensure_ocr` runs, then a dialog says what it is for, the download size in MB
      (`ocr_models.total_bytes()`), the host it comes from, and that screenshots never leave the PC, with **Download** and
      **Cancel**. Cancel returns False and changes nothing.
- [ ] Given **Download**, then the files download off the UI thread with a progress bar; on success `ensure_ocr` returns True.
- [ ] Given the download fails (no network, checksum), then the dialog shows the plain message from `ocr_models`, including the
      folder where files can be copied by hand, and returns False.
- [ ] Given "Find sensitive data" with text recognition missing, then `ensure_ocr` is called instead of card 68's status
      message, and the search continues only if it returns True.
- [ ] GUI tests monkeypatch the dialog (a modal box hangs the test run, CLAUDE.md gotcha).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/ocr.py, src/snapdoc/ocr_models.py (public functions only)
- src/snapdoc/gui/redaction_flow.py (where the "isn't installed" message is shown)

## Files to change
- src/snapdoc/gui/ocr_setup.py (new)
- src/snapdoc/gui/redaction_flow.py (call `ensure_ocr`)
- tests/test_ocr_setup.py (new)

## Tests to add
- `tests/test_ocr_setup.py`: `test_available_returns_true`, `test_cancel_returns_false`, `test_download_success`,
  `test_download_failure_message`, `test_find_sensitive_calls_ensure_ocr`

## Ready-to-paste prompt
```
Do card 69 (docs/tasks/69-ocr-setup-prompt.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/69-ocr-setup-prompt.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: offer the OCR download when needed (card 69)".
```
