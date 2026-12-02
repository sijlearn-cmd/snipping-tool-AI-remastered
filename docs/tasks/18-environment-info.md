# 18 · Environment details in the report

**Why:** Reproducibility: which OS, screen size and SnapDoc version produced the evidence.

**Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** Core evidence

## Files to read
- CLAUDE.md
- src/snapdoc/export/common.py — `info_rows`
- src/snapdoc/model.py — `ReportSettings`
- src/snapdoc/gui/settings_panel.py

## Files to change
- src/snapdoc/env_info.py (new, no Qt: OS, Python, screen sizes from `capture.list_monitors`, SnapDoc version)
- src/snapdoc/model.py (`include_env_info: bool = True`)
- src/snapdoc/export/common.py (add rows)
- src/snapdoc/gui/settings_panel.py (one checkbox)

## Steps
1. No personal data: no host name or user name.
2. Collected once at export time; if a monitor query fails, leave that row out.

## Acceptance criteria
- [x] The summary table shows OS, screens and SnapDoc version
- [x] Unticking the setting removes them
- [x] Old sessions load (default True)
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_env_info.py` with monkeypatched `platform`; `tests/test_export_docx.py`: rows present/absent.

## Ready-to-paste prompt
```
Work on docs/tasks/18-environment-info.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
