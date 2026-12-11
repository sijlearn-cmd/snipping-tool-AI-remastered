# 95 · Windows build checks that the real text-recognition pack runs

role: devops
depends: 93
size: S

**Story:** As the owner, I want the Windows build to download the real OCR pack and read text from one image, so that a broken download or unpack is caught before a tester installs the build.
**Role:** devops · **Size:** S · **Depends on:** 93 · **Roadmap item:** Round 11: owner feedback (point 5)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §5 point 4: every test uses a fake engine, so nothing ever loaded the real pack and the "never unpacked" bug shipped. A real end-to-end check on the target OS is the missing test **[Best practice: test pyramid, a few end-to-end tests on the real platform]**.

**How (our own choice; the developer may change details, not the criteria):**
- `selftest.py`: a new opt-in check `--self-test out --ocr` that calls `ocr_models.download()` into a temp folder (`SNAPDOC_OCR_DIR`), draws "alice@example.com" on a white 600 x 120 image with Pillow, runs `ocr.recognize`, and fails unless the text is found. Without `--ocr` the self-test is unchanged (no network).
- `.github/workflows/build-windows.yml`: after the existing `--self-test` step, run `dist/SnapDoc/SnapDoc --self-test out --ocr` on the **built exe** (this is what catches frozen-app import and DLL problems). Cache the pack folder with `actions/cache` keyed on `ocr_models.PACK_VERSION` + a hash of `ocr_models.py`, so it isn't re-downloaded every run.
- If GitHub's runner can't reach `files.pythonhosted.org`, stop and tell the owner (CLAUDE.md: don't work around blocks).

## Acceptance criteria
- [x] Given `--self-test out --ocr` with a fake opener and fake engine (unit test), then the self-test reports OCR as passed; with an engine that returns nothing, it fails with a clear line.
- [x] Given `--self-test out` without `--ocr`, then no network is used (opener that fails if called).
- [x] Given the Windows build workflow, then a step runs the built exe with `--ocr` and the job fails if the text is not found.
- [x] The pack is cached (`actions/cache`; the cache-hit log line can only be seen on the second Windows run) between runs (second run's log shows a cache hit).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; the Windows build is green on the PR.

## Files to read
- CLAUDE.md
- src/snapdoc/selftest.py
- .github/workflows/build-windows.yml
- src/snapdoc/ocr.py (`recognize`), src/snapdoc/ocr_models.py (`download`, `model_dir`)

## Files to change
- src/snapdoc/selftest.py
- .github/workflows/build-windows.yml
- tests/test_app.py

## Tests to add
- `test_selftest_ocr_passes_with_engine`, `test_selftest_ocr_fails_without_text`, `test_selftest_default_uses_no_network`.

## Ready-to-paste prompt
```
Do card 95 (docs/tasks/95-ocr-pack-ci-check.md). Follow CLAUDE.md and the playbook, and use the developer agent (devops role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/95-ocr-pack-ci-check.md (not CHANGELOG.md, not the board),
and open a PR titled "ci: Windows build checks the real text-recognition pack (card 95)".
```
