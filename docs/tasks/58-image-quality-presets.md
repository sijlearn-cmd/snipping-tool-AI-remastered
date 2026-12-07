# 58 · Image quality presets and shrink function

role: backend
depends: —
size: S

**Story:** As a tester, I want my reports to use only as many pixels as a page needs,
so that a 7-step report is a few MB instead of 10-20 MB and I can email it.
**Role:** backend · **Size:** S · **Depends on:** — · **Roadmap item:** — (bug: report file size)

**Why:** full-resolution screenshots make a 7-step report 13.2 MB (Word) / 20.3 MB (PDF). Measurements, sources and the
owner's decisions: [REPORT_SIZE_REQUIREMENTS.md](../REPORT_SIZE_REQUIREMENTS.md) (R1, R2). This card adds the data and the
pure function only; card 59 wires it into the exporters, card 60 adds the controls.

## Acceptance criteria
- [ ] Given `ReportSettings()`, then `image_quality == "standard"`
- [ ] Given `ReportSettings.from_dict({})` (an old session) or `{"image_quality": "nonsense"}`, then `image_quality == "standard"`
- [ ] Given `export/image_quality.py`, then `QUALITIES` is data (an ordered registry, not if/else chains) with these ids, labels and rules, in this order:
      `original` "Original" (unchanged), `high` "High" (fit within 1600 × 2200 px, RGB PNG),
      `compact` "Full size, compact" (full size, 256-colour PNG), `standard` "Standard (recommended)" (fit within 1600 × 2200 px, 256-colour PNG); `DEFAULT_QUALITY = "standard"`
- [ ] Given a 2560 × 1440 image and `standard`, when `shrink_image(img, "standard")` runs, then the result is 1600 × 900, mode `P` with at most 256 colours
- [ ] Given an 800 × 600 image and `high` or `standard`, then the size stays 800 × 600 (never enlarges)
- [ ] Given `original`, then `prepare_file(path, "original", workdir)` returns `path` itself (no copy, no re-encode)
- [ ] Given any other choice, then `prepare_file` writes a new PNG (optimize on) in `workdir` and returns its path; the source file is unchanged
- [ ] Given a 7-image generated set (like the requirements' method), then `standard` total bytes ≤ 25 % of `original` total bytes
- [ ] Given `estimate_bytes(paths, quality, sample=3)`, then it shrinks at most 3 of the images in memory and scales by the count; for `original` it returns the sum of file sizes; result within ±40 % of the real total on the generated set
- [ ] Given `export/image_quality.py`, then it imports no Qt and is under 150 lines
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- docs/REPORT_SIZE_REQUIREMENTS.md (§3 only)
- src/snapdoc/model.py (`ReportSettings` only)
- src/snapdoc/imaging/operations.py (`Resize` only: reuse its LANCZOS fit-within logic, don't copy it)

## Files to change
- src/snapdoc/model.py (add `image_quality: str = "standard"`; unknown values → `"standard"` in `from_dict`)
- src/snapdoc/export/image_quality.py (new: `QUALITIES`, `DEFAULT_QUALITY`, `shrink_image`, `prepare_file`, `estimate_bytes`)
- tests/test_image_quality.py (new)
- tests/test_session.py (round-trip of the new field, old-session default)

## Steps
1. Model each choice as a small frozen dataclass (`id`, `label`, `max_size: tuple[int, int] | None`, `colours: int | None`).
2. Quantize with `Image.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)` after converting to RGB
   (no dithering: it adds noise that PNG compresses badly). Keep an RGBA image's transparency out of scope: convert to RGB.
3. Validate the stored value in `from_dict` against a plain tuple of ids kept in `model.py` (model must not import export).
   Add a test that the tuple matches `QUALITIES` keys, so the two can't drift.

## Tests to add
- `tests/test_image_quality.py`: `test_registry_order_and_default`, `test_standard_fits_and_quantizes`, `test_never_enlarges`,
  `test_original_returns_same_path`, `test_prepare_file_leaves_source_unchanged`, `test_standard_is_under_quarter_of_original`,
  `test_estimate_is_close`, `test_ids_match_model_tuple`
- `tests/test_session.py`: `test_image_quality_round_trips`, `test_old_session_defaults_to_standard`

## Ready-to-paste prompt
```
Do card 58 (docs/tasks/58-image-quality-presets.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/58-image-quality-presets.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: image quality presets for smaller reports (card 58)".
```
