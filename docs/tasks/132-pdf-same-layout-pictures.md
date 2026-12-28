# 132 · A PDF never shows one screenshot in place of another

role: backend
depends: —
size: S

**Story:** As a tester who captures the same screen before and after a change, I want each PDF step to show its own screenshot, so that the report never contains the wrong evidence.
**Role:** backend · **Size:** S · **Depends on:** — (shares both files with card 127: do this one first, never in parallel) · **Roadmap item:** — (bug: found while checking the Round 13 build, 2026-12-28)

**Why (reproduced on `c8d94cc`, version 0.3.0):** export two screenshots with the same layout but different colours, e.g. a green bar and then a red bar. The PDF shows the green picture on both steps, with no warning. The Word report is correct.

`_png_flowable` names each picture `hashlib.sha1(data)`, so that the same picture is stored only once. `data` is only the PNG's pixel data. In a picture with a colour palette the pixels are just numbers ("colour 1"), and the colours themselves are in `palette`, which is not in the name. Same layout + other colours = same name, so the second picture is never stored.

| Image quality | Affected |
|---|---|
| Standard (the default), Full size compact | yes |
| Original | only if the screenshot file itself has a palette (e.g. some imported PNGs) |
| High | no (no palette) |

How often: every time on very simple screens (28 of 28 colour pairs tried), rarely on a realistic page (1 of 28: red and dark red). The bug has been there since 2026-12-09 or earlier; Round 13 did not cause it.

**How (our own choice; the developer may change details, not the criteria):**
- Build the name from everything that decides how the picture looks: width, height, bit depth, colours per pixel, palette and pixel data. One line in `_png_flowable`. Tried in a scratch copy: the tests below, `test_export_pdf.py` and `test_export_size.py` passed.
- Keep storing an identical picture only once, so files don't grow.

## Acceptance criteria
- [x] Given two steps whose screenshots have the same layout but different colours, when exported to PDF at each image quality, then each step shows its own picture.
- [x] Given two "Original" quality steps whose PNG files have a palette, then the same holds.
- [x] Given the same picture in two steps, then the PDF still stores it once.
- [x] Each new test was seen to fail before the fix (say so in the PR). `test_same_picture_stored_once` and the High / Original RGB cases describe what already works, so they pass before the fix.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/pdf_export.py (`_png_passthrough`, `_png_flowable`)
- src/snapdoc/export/image_quality.py (`QUALITIES`, `shrink_image`)
- tests/test_export_pdf.py (imports, `_build`)

## Files to change
- src/snapdoc/export/pdf_export.py
- tests/test_export_pdf.py

## Tests to add
- `tests/test_export_pdf.py`: `test_same_layout_different_colours` (standard, compact, high, original, and original with a palette PNG), `test_same_picture_stored_once`.
- Test pictures: a white 800 x 500 image with one bar, green (30, 140, 60) in the first and red (200, 35, 35) in the second. No text: text usually hides the bug.
- **Trap:** don't compare pixels from pypdf's `page.images`. It reads these 2-colour pictures as plain white, so the test fails even with the fix. Compare the stored objects instead: `page["/Resources"]["/XObject"].raw_get(name).idnum` must differ, and the palette (`/ColorSpace`, 4th item, `.original_bytes`) must contain that step's own colour.

## Ready-to-paste prompt
```
Do card 132 (docs/tasks/132-pdf-same-layout-pictures.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/132-pdf-same-layout-pictures.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: a PDF never shows one screenshot in place of another (card 132)".
```
