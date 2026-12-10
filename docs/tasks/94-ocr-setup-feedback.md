# 94 · Text-recognition setup says clearly what happened

role: frontend
depends: 93
size: S

**Story:** As a tester, I want the setup pop-up to tell me when the download finished, failed or is already done, so that I know whether text recognition is installed without guessing.
**Role:** frontend · **Size:** S · **Depends on:** 93 · **Roadmap item:** Round 11: owner feedback (point 5)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §5: "I clicked Download but nothing came of it. I am not sure if it even downloaded." Today a success closes the pop-up silently and a later failure is only an 8-second status-bar message.

**How (our own choice; the developer may change details, not the criteria):**
- Progress: show "Downloading 34 of 95 MB…" under the bar, then "Unpacking…" while card 93's unpack runs.
- After the download, check `ocr.available()` again in the dialog. If True: text "Text recognition is ready. Looking for sensitive data now." and close after the tester clicks **OK** (or 1.5 s). If False although the download said OK: show the reason (from `ocr.recognize`'s `OcrUnavailable`) and the folder path with an **Open folder** button (`QDesktopServices.openUrl`).
- If the pack is already installed but the engine can't load (e.g. a missing Windows DLL), the dialog does not offer **Download** again; it says "Text recognition is installed but could not start" with the reason, so the tester isn't sent round in a loop.
- No modal `QMessageBox` (hangs GUI tests, CLAUDE.md gotcha); everything stays inside `OcrSetupDialog`.

## Acceptance criteria
- [ ] Given a download in progress, then the dialog shows the MB done and total, then "Unpacking…".
- [ ] Given the download and unpack succeed and the engine loads, then the dialog says text recognition is ready, and the search starts after OK.
- [ ] Given the download succeeds but the engine can't load, then the dialog shows the reason and the folder with an Open folder button, and does not offer Download again.
- [ ] Given the pack is already installed but broken, when the tester clicks Find sensitive data, then they see "installed but could not start" with the reason, not the download offer.
- [ ] Error case: given no network, then the dialog shows the existing plain message (host name, folder for copying by hand) and a Close button.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/ocr_setup.py
- src/snapdoc/ocr_models.py (`download`, `is_installed` after card 93)
- src/snapdoc/ocr.py (`available`, `OcrUnavailable`)

## Files to change
- src/snapdoc/gui/ocr_setup.py
- tests/test_ocr_setup.py

## Tests to add
- `tests/test_ocr_setup.py`: `test_progress_shows_mb`, `test_success_says_ready`, `test_downloaded_but_engine_fails_shows_reason`, `test_installed_but_broken_no_download_offer`, `test_offline_message`.

## Ready-to-paste prompt
```
Do card 94 (docs/tasks/94-ocr-setup-feedback.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/94-ocr-setup-feedback.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: text-recognition setup says clearly what happened (card 94)".
```
