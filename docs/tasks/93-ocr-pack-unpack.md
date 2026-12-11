# 93 · Unpack the text-recognition pack so Find sensitive data works (bug)

role: backend
depends: —
size: M

**Story:** As a tester, I want text recognition to work after the one-time download, so that *Find sensitive data* finds things instead of asking me to download again.
**Role:** backend · **Size:** M · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 5, bug)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §5. `ocr_models.download()` saves 12 `.whl` files and never unpacks them, although [ADR 0004](../adr/0004-local-ocr.md) §Decision 3 says they are "unzipped to" the folder. `ocr.available()` looks for the `rapidocr_onnxruntime` package folder on `sys.path`, finds only `.whl` files, and answers "not available" forever, so the setup pop-up returns on every click.

**How (our own choice; the developer may change details, not the criteria):**
- A wheel is a zip file **[Standard: PEP 427]**. After all files pass their SHA-256 check, unpack each into `model_dir() / "site"` with `zipfile`, refusing any member whose path is absolute or contains `..` (zip-slip, **[Standard: OWASP path traversal]**). Unpack into `site.part/`, then rename to `site/` so a half-unpacked folder is never used. Write `site/.snapdoc-pack` with `PACK_VERSION` last.
- `is_installed()` = the marker exists with the right version (not "the .whl files exist"). `download()` with the wheels present but not unpacked only unpacks (no network). After a good unpack the `.whl` files may be deleted to save ~95 MB on disk.
- `ocr._add_to_path` adds `model_dir()/site`, not the folder of wheels. One folder function only: `ocr.default_models_dir()` calls `ocr_models.model_dir()` (today they differ on `XDG_DATA_HOME`).
- Windows DLLs: onnxruntime and OpenCV load `.dll`s from their own package folders. Call `os.add_dll_directory()` for `site/onnxruntime/capi` and `site/cv2` when they exist (Windows only; Python 3.8+ no longer searches `PATH` for DLLs **[Standard: Python docs, os.add_dll_directory]**).
- Leave ADR 0004 as is but add one line under Decision 3: "Unpacked to `<folder>/site`; card 93."

## Acceptance criteria
- [x] Given the 12 wheels downloaded and checked, when `download()` finishes, then `model_dir()/site/rapidocr_onnxruntime/__init__.py` exists and `is_installed()` is True.
- [x] Given a pack folder that has the `.whl` files but no `site/` (what testers on 0.3.0 have today), when `download()` runs, then it unpacks without opening any URL.
- [x] Given the pack unpacked, when `ocr.available()` runs, then it returns True (tested with a tiny fake wheel that holds a `rapidocr_onnxruntime` package).
- [x] Error case: given a wheel holding a member `../evil.py` or an absolute path, when unpacking, then it raises `ModelDownloadError`, nothing is written outside the folder and `is_installed()` stays False.
- [x] Error case: given unpacking stops halfway (e.g. disk full), then no `site/` folder is left and the next run starts the unpack again.
- [x] `ocr.default_models_dir()` and `ocr_models.model_dir()` return the same folder with and without `XDG_DATA_HOME` / `SNAPDOC_OCR_DIR`.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/adr/0004-local-ocr.md (Decision only)
- src/snapdoc/ocr_models.py
- src/snapdoc/ocr.py (`default_models_dir`, `_add_to_path`, `available`, `_real_engine`)

## Files to change
- src/snapdoc/ocr_models.py
- src/snapdoc/ocr.py
- tests/test_ocr_models.py
- tests/test_ocr.py
- (one line) docs/adr/0004-local-ocr.md

## Tests to add
- `tests/test_ocr_models.py`: `test_download_unpacks_wheels`, `test_unpack_only_when_wheels_present` (opener that fails if called), `test_zip_slip_refused`, `test_half_unpack_is_not_installed`, `test_installed_means_marker`.
- `tests/test_ocr.py`: `test_available_after_unpack` (fake wheel built in `tmp_path`, `SNAPDOC_OCR_DIR` set), `test_one_models_folder`.

## Ready-to-paste prompt
```
Do card 93 (docs/tasks/93-ocr-pack-unpack.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/93-ocr-pack-unpack.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: unpack the text-recognition pack so Find sensitive data works (card 93)".
```
