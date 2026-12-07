# 59 · Word, PDF and HTML use the image quality

role: backend
depends: 58
size: S

**Story:** As a tester, I want Word, PDF and HTML reports to use the report's image quality,
so that a 7-step Standard report is about 2-4 MB, while Markdown and JSON keep the original screenshots for other tools.
**Role:** backend · **Size:** S · **Depends on:** 58 · **Roadmap item:** — (bug: report file size)

**Why:** card 58 adds the choices; this card makes the exporters use them and adds a size budget test so sizes can't
creep back. See [REPORT_SIZE_REQUIREMENTS.md](../REPORT_SIZE_REQUIREMENTS.md) R3 and R7.

## Acceptance criteria
- [ ] Given `prepared_images(steps, quality)`, then each yielded path is the rendered image (marks and redaction applied) passed through `image_quality.prepare_file(..., quality, tmp)`; `quality` defaults to `"original"`, so callers that don't pass it are unchanged
- [ ] Given an edited step (a mark) and `standard`, then the mark is drawn at full size first and shrunk after (test: the exported image is ≤ 1600 px wide and the mark's colour is present)
- [ ] Given Word, PDF and HTML export, then they pass `settings.image_quality`
- [ ] Given Markdown and JSON export, then their images folder still holds the full-size rendered screenshots (no change)
- [ ] Given 7 generated 2560 × 1440 screenshots with a noisy photo area (helper in the test), when exported at `standard`, then Word ≤ 5 MB, PDF ≤ 6 MB, HTML ≤ 5 MB (size budget)
- [ ] Given the same steps at `original`, then Word is at least 3× bigger than at `standard` (proves the setting is used)
- [ ] Given the CLI (`snapdoc-report` / `cli.py`), then it uses the settings default (`standard`) with no new flag (a flag can be a later card)
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- docs/REPORT_SIZE_REQUIREMENTS.md (§3 R3, R7)
- src/snapdoc/export/common.py (`prepared_images` only)
- src/snapdoc/export/image_quality.py (public functions only, from card 58)
- src/snapdoc/export/docx_export.py, pdf_export.py, html_export.py (`export_*` and the `prepared_images` call only)

## Files to change
- src/snapdoc/export/common.py
- src/snapdoc/export/docx_export.py, src/snapdoc/export/pdf_export.py, src/snapdoc/export/html_export.py (one-line change each: pass `s.image_quality`)
- tests/test_export_size.py (new: size budget and per-format checks)

## Steps
1. Keep the shrink inside `prepared_images`' temporary folder, so nothing new is left on disk.
2. Generate test images in memory with Pillow only (`Image.effect_noise` plus a blur for the photo area, a seeded `random`
   for the text); numpy is not a dependency. No binary fixtures in git.
   Keep the size test under ~10 s: 7 images is enough.

## Tests to add
- `tests/test_export_size.py`: `test_standard_report_within_budget[docx|pdf|html]`, `test_original_is_much_bigger`,
  `test_marks_drawn_before_shrink`, `test_markdown_and_json_keep_full_size`

## Ready-to-paste prompt
```
Do card 59 (docs/tasks/59-exports-use-image-quality.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/59-exports-use-image-quality.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Word, PDF and HTML reports use the image quality (card 59)".
```
