# 01 · Add pytest and characterization tests for report.py and session.json

**Why:** Lock in today's behaviour before we move code, so refactors can't silently break exports or old sessions.

**Size:** S  ·  **Depends on:** —

## Files to read
- CLAUDE.md
- report.py
- app.py — only `save_session` / `load_session` (grep for them)
- samples/make_sample.py

## Files to change
- requirements-dev.txt (new: pytest)
- tests/conftest.py (new)
- tests/test_report.py (new)
- tests/test_session_format.py (new)

## Steps
1. Add `requirements-dev.txt` with `-r requirements.txt` and `pytest>=8`.
2. conftest.py: fixture `sample_images(tmp_path)` that draws 3 small PNGs with Pillow.
3. test_report.py: `ReportSettings.to_dict/from_dict` round-trip, unknown keys ignored, `from_dict(None)` gives defaults; `export_docx` and `export_pdf` create non-empty files; the docx contains the title and every caption (read it back with python-docx); watermark on/off both export.
4. test_session_format.py: copy `save_session`'s dict-building logic into a test helper, write a session.json with 2 steps, read it back and check the exact keys `app, version, settings, steps[file, caption, captured_at]`. Also load `samples/demo_session/session.json` and check it has 5 steps whose files exist.
5. Do not change app code.

## Acceptance criteria
- [ ] `pip install -r requirements-dev.txt && pytest -q` passes on a machine with no display
- [ ] At least 8 tests
- [ ] No file outside the list above changed
- [ ] `pytest -q` passes

## Tests to add
- The four files above are the tests.

## Ready-to-paste prompt
```
Work on docs/tasks/01-pytest-characterization.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 01: Add pytest and characterization tests for report.py and session.json".
```
