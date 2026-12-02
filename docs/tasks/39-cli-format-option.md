# 39 · CLI: `--format` option (docx, pdf, html, md, json)

**Why:** The existing `snapdoc-report` command (folder of screenshots → report) only knows Word or
`--pdf`. It should offer every format the app exports. This is format parity, not a test-automation hook.

**Status:** todo  ·  **Role:** backend  ·  **Size:** S  ·  **Depends on:** 37  ·  **Roadmap item:** Export to HTML and JSON

**Story:** As a tester with a folder of screenshots, I want `snapdoc-report <folder> --format json`
(or html, md), so that I get the same formats the app offers without opening it.

## Acceptance criteria
- [ ] Given a folder of screenshots, when `snapdoc-report <folder> --format json` runs, then `<title>.json` and `images/` are written and the exit code is 0
- [ ] Given `--format html` or `--format md`, when it runs, then that format is written (every key of `export.EXPORTERS` is a valid choice, read from it, not a second list)
- [ ] Given an old command with `--pdf` and no `--format`, when it runs, then a PDF is written as before (no breaking change); with neither, Word as before
- [ ] Given `--pdf --format json`, when it runs, then argparse exits with an error saying to use one of them
- [ ] Given `--format xml`, when it runs, then argparse exits with code 2 and lists the valid formats
- [ ] Given `-o out.json` with `--format json`, when it runs, then the file goes to that path; the default name uses the format's extension (`.md` for md)
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass

## Files to read
- CLAUDE.md
- src/snapdoc/cli.py
- src/snapdoc/export/__init__.py (`EXPORTERS` only)
- tests/test_cli.py
- README.md (the `snapdoc-report` example only)

## Files to change
- src/snapdoc/cli.py
- tests/test_cli.py
- README.md (one more example line with `--format json`)

## Steps
1. `--format` with `choices=sorted(EXPORTERS)`; keep `--pdf` as a shortcut for `--format pdf`
   (a mutually exclusive group gives the error in criterion 4 for free).
2. Extension = the format key (`docx`, `pdf`, `html`, `md`, `json`); keep the existing default title-based name.
3. Leave `docs/USER_GUIDE.md` alone (card 38 edits it); its `--pdf` example stays valid.

## Tests to add
- `tests/test_cli.py`: `test_format_json`, `test_every_exporter_is_a_choice`, `test_pdf_flag_still_works`,
  `test_pdf_and_format_conflict`, `test_unknown_format_exits_2`, `test_output_path_and_default_extension`.

## Ready-to-paste prompt
```
Do card 39 (docs/tasks/39-cli-format-option.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/39-cli-format-option.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: snapdoc-report --format option (card 39)".
```
