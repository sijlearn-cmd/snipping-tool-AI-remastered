# 72 · Docs for text recognition and sensitive data

role: docs
depends: 70, 71
size: S

**Story:** As a tester, I want the User Guide to explain Find sensitive data, Copy text and the one-time download, so that I
know what SnapDoc does with my screenshots.
**Role:** docs · **Size:** S · **Depends on:** 70, 71 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

## Acceptance criteria
- [x] Given `docs/USER_GUIDE.md`, then a "Find and hide sensitive data" section covers: the ⋯ menu commands (this step, all
      steps), what it looks for (email, card, IBAN, phone, IP address, tokens and API keys), selecting and dropping
      proposals, that redactions are black and can be undone, Copy text, the one-time download (size, host), and that
      screenshots and text never leave the PC. It also says the tester stays responsible: the finder can miss values.
- [x] Given `docs/ARCHITECTURE.md`, then a recipe "Add a sensitive-data detector" (one entry in `sensitive.DETECTORS` + a test).
- [x] Given `CLAUDE.md`, then the file map gains one row (OCR: `ocr.py`, `ocr_models.py`, `ocr_types.py`; sensitive data:
      `sensitive.py`, `redaction_review.py`, `gui/redaction_flow.py`, `gui/ocr_setup.py`) and Gotchas gains the lines the
      cards' `changes/` notes asked for, briefly.
- [ ] `.claude/agents/docs.md` exists, copied from the playbook's `templates/agents/docs.md` (first docs card).
- [x] Every link in the changed docs resolves; ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/USER_GUIDE.md (contents list and the mark-up section)
- docs/ARCHITECTURE.md (Recipes)
- changes/63-*.md … changes/71-*.md (if not yet folded) or the Round 9 lines in CHANGELOG.md

## Files to change
- docs/USER_GUIDE.md
- docs/ARCHITECTURE.md
- CLAUDE.md
- .claude/agents/docs.md (new, a copy)

## Tests to add
- None (docs only). The project checks must stay green.

## Ready-to-paste prompt
```
Do card 72 (docs/tasks/72-privacy-docs.md). Follow CLAUDE.md and the playbook, and use the docs agent
(copy it from the playbook's templates/agents/docs.md as the card says).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/72-privacy-docs.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: text recognition and sensitive data (card 72)".
```
