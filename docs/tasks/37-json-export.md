# 37 · JSON export (exporter only)

**Why:** Teams' own scripts and tools need the evidence as data, not as a Word or PDF page they would
have to scrape. SnapDoc doesn't integrate with those tools itself; a documented JSON export lets them read it.

**Status:** todo  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Export to HTML and JSON

**Story:** As a test-automation engineer, I want a SnapDoc report as a JSON file plus its screenshots,
so that my scripts can read the steps, results and images without parsing a document.

Design: [ADR 0002](../adr/0002-json-report-format.md) (read it first: it fixes the key names).

## Acceptance criteria
- [x] Given the 3 sample steps and settings, when `export("json", ...)` runs, then the .json parses, starts with `"schema_version": 1`, and has exactly the top-level keys of ADR 0002 in that order
- [x] Given those steps, when exported, then `images/step_01.png` … `step_03.png` exist next to the .json and each step's `"image"` is that relative path (forward slashes)
- [x] Given a step with no caption, when exported, then its `"caption"` is `""` and `"heading"` is `"Step 3"` (same text as `common.step_heading`)
- [x] Given a step with status "fail" and expected/actual notes, when exported, then `"status": "fail"` and both notes are there; a step with no status or notes has null for all three; `summary` counts match (`passed`, `failed`, `blocked`, `not_set`)
- [x] Given a step with one mark (box or redact), when exported, then `"marks": 1` and the saved PNG is the rendered image (differs from the original file), and no mark data or original path appears in the JSON
- [x] Given a caption `Café — 日本語 ✓ "quoted" <b>`, when exported, then the file is UTF-8, the text reads back unchanged, and is not `\u`-escaped in the file
- [x] Given no steps at all, when exported, then the JSON is valid with `"steps": []`, `summary.steps` 0, and no images/ folder is created
- [x] Given `include_env_info` off and `show_timestamps` off, when exported, then `"system"` is `{}` and every `captured_at` is null; with it on, `system` has no host name or user name
- [x] Given an earlier export with 5 steps in the same folder, when 2 steps are exported, then only `step_01.png` and `step_02.png` remain
- [x] Given an output path whose parent is a file (cannot be written), when exported, then an `OSError` is raised and no partial .json is left behind
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass; no file over 300 lines

## Files to read
- CLAUDE.md, docs/adr/0002-json-report-format.md
- docs/ARCHITECTURE.md (recipe "Add an export format" only)
- src/snapdoc/export/__init__.py
- src/snapdoc/export/common.py (`info_rows`, `step_status`, `status_summary`, `step_notes`, `step_heading`, `prepared_images`)
- src/snapdoc/export/markdown_export.py (the images/ folder pattern to copy)
- src/snapdoc/env_info.py (`env_rows` only), src/snapdoc/model.py (`Step`, `ReportSettings`, `STEP_STATUSES`)
- tests/test_export_markdown.py and tests/conftest.py (`sample_steps`, `settings`) for style

## Files to change
- src/snapdoc/export/json_export.py (new, no Qt)
- src/snapdoc/export/__init__.py (import, `EXPORTERS["json"]`, `__all__`, docstring)
- tests/test_export_json.py (new)

## Steps
1. `export_json(steps, settings, out_path, template=None) -> str`, same signature as the others.
   Build a plain dict in ADR 0002's key order; `template` is unused except its id (`settings.template`).
2. Reuse `common` helpers: `step_status`, `step_heading`, `prepared_images`, `env_rows`; read notes
   with `step.extra` keys from `STEP_NOTE_KEYS` (null when blank). Count statuses per step; don't
   parse the `status_summary` string.
3. Images: same `images/step_NN.png` names as Markdown, delete old `step_*.png` first, skip the
   folder when there are no steps. Don't edit `markdown_export.py`.
4. Write atomically: dump to `<out>.tmp` with `json.dump(..., indent=2, ensure_ascii=False)` and
   `encoding="utf-8"`, then `os.replace` onto the final name, so a reading script never sees half a file.
5. Version from `snapdoc.__version__`; `generated_at` = `datetime.now().astimezone().isoformat(timespec="seconds")`.

## Tests to add
- `tests/test_export_json.py`: `test_schema_version_and_top_level_keys`, `test_images_written_and_linked`,
  `test_step_without_caption`, `test_status_notes_and_summary`, `test_marks_counted_image_rendered`,
  `test_non_ascii_round_trip`, `test_no_steps`, `test_privacy_env_off_and_timestamps_off`,
  `test_old_images_removed`, `test_unwritable_output_raises_and_leaves_no_file`, `test_registered`
  (one per acceptance line, in that order).

## Ready-to-paste prompt
```
Do card 37 (docs/tasks/37-json-export.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/37-json-export.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: JSON export (card 37)".
```
