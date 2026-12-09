# 67 · Download the text-recognition files, with a checksum

role: backend
depends: 63
size: S

**Story:** As a tester, I want to download the text-recognition files once, seeing their size and progress, so that the
installer stays small and I choose when SnapDoc uses the network.
**Role:** backend · **Size:** S · **Depends on:** 63 · **Roadmap item:** — (Round 9: privacy and text, gap G4)

Design: [ADR 0004](../adr/0004-local-ocr.md). **Only if the ADR downloads files on first use.** If it ships everything in
the installer, the orchestrator marks this card "not needed" on the board and card 69 drops its download part.

## Acceptance criteria
- [ ] `src/snapdoc/ocr_models.py`: `MODEL_FILES` is data (name, url, sha256, size in bytes) copied from the ADR;
      `model_dir() -> Path` (the ADR's per-user folder; the `SNAPDOC_OCR_DIR` environment variable overrides it, for tests);
      `is_installed() -> bool` (every file present with the right size);
      `download(progress=None, opener=None) -> None`; `total_bytes() -> int`.
- [ ] Given files served by a fake opener, when `download` runs, then each file lands in `model_dir()`, `progress(done, total)`
      reaches `total_bytes()`, and `is_installed()` is True.
- [ ] Given a file whose SHA-256 doesn't match, then `ModelChecksumError` is raised and no partial file is left in
      `model_dir()` (write to a temporary name, rename only after the check).
- [ ] Given the opener raises a network error, then `ModelDownloadError` with a plain message that names the host and the
      folder where files can be copied by hand.
- [ ] Given `is_installed()` is already True, then `download` opens nothing.
- [ ] Given any run, then the fake opener saw only URLs listed in `MODEL_FILES` (nothing else is ever contacted).
- [ ] No Qt; under 200 lines.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/adr/0004-local-ocr.md

## Files to change
- src/snapdoc/ocr_models.py (new)
- tests/test_ocr_models.py (new)

## Tests to add
- `tests/test_ocr_models.py`: `test_download_and_installed`, `test_bad_checksum_leaves_nothing`, `test_network_error_message`,
  `test_no_download_when_installed`, `test_only_listed_urls`, `test_env_overrides_dir`

## Ready-to-paste prompt
```
Do card 67 (docs/tasks/67-ocr-model-download.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/67-ocr-model-download.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: OCR file download with checksum (card 67)".
```
