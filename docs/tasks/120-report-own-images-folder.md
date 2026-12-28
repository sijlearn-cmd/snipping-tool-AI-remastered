# 120 · Each Markdown / JSON report gets its own images folder

role: backend
depends: 119
size: M

**Story:** As a tester who saves several reports in one folder, I want each to keep its own screenshots, so that an older report never shows another test's evidence.
**Role:** backend · **Size:** M · **Depends on:** 119 · **Roadmap item:** — (bug: found in the live app check, 2026-12-28)

**Why (reproduced on 0.3.0):** export report A, then report B, as Markdown into the same folder: A's `images/step_01.png` is replaced by B's, so A now shows the wrong evidence with no warning. JSON uses the same `images/` folder, so the two formats also overwrite each other. Both exporters first delete every `images/step_*.png`, including files SnapDoc didn't create.

**How (our own choice; the developer may change details, not the criteria):**
- **Decision for the owner (merging this card accepts it):** the folder becomes `<report file name>_<format>_images`, e.g. `Login_test_md_images/`. This changes the folder named in ADR 0002, so add a dated amendment there. The JSON `image` value stays a relative path with forward slashes, so `schema_version` stays 1; scripts that read `image` keep working, scripts that hard-code `images/` don't.
- One Qt-free helper module, `export/images_folder.py`, used by both exporters: folder name, and clearing old pictures.
- Re-exporting to the same file may replace that report's own `step_NN.png` files and remove extra ones; match exactly `step_` + digits + `.png`, nothing else.
- Report names often contain spaces, which break Markdown image links: use a safe folder name or percent-encode the link. Two different report names must not end up with the same folder.
- Leave existing `images/` folders alone: older reports still link to them.

## Acceptance criteria
- [ ] Given two Markdown reports with different names in one folder, then each report's links open its own screenshots.
- [ ] Given a Markdown and a JSON report with the same name in one folder, then neither changes the other's pictures.
- [ ] Given the same report exported again with fewer steps, then its extra old pictures are gone.
- [ ] Given a user file such as `step_logo.png` in the pictures folder, or an old `images/` folder, then it is untouched.
- [ ] Given a report name with spaces, brackets or non-English letters, then every Markdown link and JSON `image` path points to a real file.
- [ ] Given the user guide and ADR 0002, then both describe the new folder.
- [ ] Each new test was seen to fail before the fix (say so in the PR).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/markdown_export.py
- src/snapdoc/export/json_export.py
- docs/adr/0002-json-report-format.md
- docs/USER_GUIDE.md ("Export" section only)
- tests/test_export_markdown.py, tests/test_export_json.py, tests/test_cli.py, tests/test_export_size.py (only the tests that use `images`)

## Files to change
- src/snapdoc/export/images_folder.py (new)
- src/snapdoc/export/markdown_export.py
- src/snapdoc/export/json_export.py
- tests/test_images_folder.py (new), plus the four test files above where they expect `images`
- docs/adr/0002-json-report-format.md, docs/USER_GUIDE.md (short edits)

## Tests to add
- `tests/test_images_folder.py`: `test_two_reports_keep_their_own_images`, `test_markdown_and_json_same_name`, `test_reexport_removes_only_own_extra_images`, `test_user_files_and_old_images_folder_untouched`, `test_links_resolve_for_odd_names`.

## Ready-to-paste prompt
```
Do card 120 (docs/tasks/120-report-own-images-folder.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then fix. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/120-report-own-images-folder.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: each Markdown and JSON report gets its own images folder (card 120)".
```
