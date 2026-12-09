# 66 · Text recognition (OCR) engine module

role: backend
depends: 63
size: M

**Story:** As a tester, I want SnapDoc to read the text in a screenshot on my own PC, so that it can find sensitive data
and let me copy text, without sending anything away.
**Role:** backend · **Size:** M · **Depends on:** 63 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

Design: [ADR 0004](../adr/0004-local-ocr.md) (read it first). If the ADR names things differently from this card, follow
the ADR and say so in the PR.

## Acceptance criteria
- [ ] `src/snapdoc/ocr.py`: `available() -> bool`; `recognize(img, models: Path | None = None) -> list[TextBox]` (boxes in
      the image's own pixels, in reading order; `models=None` = the location the ADR names); `OcrUnavailable` (a plain
      message) when the engine or its files are missing; `set_engine(engine)` as a test seam.
- [ ] Given `import snapdoc.ocr`, then the engine library is **not** imported yet (it loads on the first `recognize`).
- [ ] Given a fake engine set with `set_engine`, when `recognize` runs, then the fake's lines come back as `TextBox`es with
      whole-pixel boxes, in reading order.
- [ ] Given no engine installed, then `available()` is False and `recognize` raises `OcrUnavailable`; the app still starts.
- [ ] Given the real engine installed (the test is skipped otherwise, `pytest.importorskip`), when `recognize` runs on a
      Pillow-drawn image with "Sign in jane@example.com" at 16 px, then one `TextBox` contains "jane@example.com" and its
      box overlaps where it was drawn.
- [ ] `pyproject.toml` gets the extra the ADR names (for example `ocr = [...]`); `packaging/snapdoc.spec` includes what the
      ADR says ships in the installer (CLAUDE.md gotcha: libraries that read their own files need `collect_data_files`).
      The Windows build job stays green.
- [ ] If the ADR asks one CI job to install the real engine, `.github/workflows/tests.yml` does so (a 5th file, allowed).
- [ ] `ocr.py` imports no Qt and is under 300 lines.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/adr/0004-local-ocr.md
- src/snapdoc/ocr_types.py
- packaging/snapdoc.spec, pyproject.toml (dependencies and extras)

## Files to change
- src/snapdoc/ocr.py (new)
- pyproject.toml
- packaging/snapdoc.spec
- tests/test_ocr.py (new)

## Tests to add
- `tests/test_ocr.py`: `test_import_is_lazy`, `test_fake_engine_boxes`, `test_unavailable_message`, `test_real_engine_reads_email`
  (skipped without the engine)

## Ready-to-paste prompt
```
Do card 66 (docs/tasks/66-ocr-engine-module.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/66-ocr-engine-module.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: local OCR engine module (card 66)".
```
