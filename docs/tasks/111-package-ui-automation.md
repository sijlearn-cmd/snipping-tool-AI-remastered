# 111 · Windows build ships the UI Automation wrapper

role: devops
depends: 110
size: S

**Story:** As the owner installing SnapDoc from the Windows build, I want smart captions to work in the installed app, not only from source, so that the feature reaches testers.
**Role:** devops · **Size:** S · **Depends on:** 110 · **Roadmap item:** Smarter capture: click captions (gap G3)

**Why:** [ADR 0006](../adr/0006-captions-from-ui-automation.md) decision 5. `comtypes` writes its UIA wrapper the first time it runs; a frozen app may not be able to, so the build must make it and bundle it (**Likely**, see the ADR). CLAUDE.md: "Always check a new build with `--self-test`".

**How (our own choice; the developer may change details, not the criteria):**
- `build-windows.yml`: before `pyinstaller`, a step runs `python -c "import comtypes.client as c; c.GetModule('UIAutomationCore.dll')"`.
- `packaging/snapdoc.spec`: add `collect_submodules("comtypes")` (it includes the generated `comtypes.gen` modules) to `hiddenimports`.
- `selftest.py`: on Windows, the self-test also calls `element_info.focused_element()` and fails (non-zero exit, a clear log line) if the UIA wrapper can't be loaded. "No element" is fine; "can't load" is a failure. Off Windows the check is skipped.

## Acceptance criteria
- [x] Given the Windows build workflow, then the wrapper step runs before `pyinstaller` (checked by `tests/test_ci_workflows.py`).
- [x] Given `packaging/snapdoc.spec`, then `comtypes` submodules are in `hiddenimports` (checked by a test that reads the spec text).
- [x] Given a self-test on Linux, then the UIA check is skipped and the self-test passes.
- [x] Given a fake `element_info` that can't load the wrapper on "win32", then the self-test exits non-zero with "UI Automation" in the log.
- [ ] Given the full checks on `integration/<round>`, then the Windows build's `--self-test` passes with the real wrapper (CI, not local). *(left open: only CI on the integration branch can prove it)*
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- packaging/snapdoc.spec
- .github/workflows/build-windows.yml (the build and self-test steps only)
- src/snapdoc/selftest.py
- src/snapdoc/element_info.py (public functions only)

## Files to change
- packaging/snapdoc.spec
- .github/workflows/build-windows.yml
- src/snapdoc/selftest.py
- tests/test_ci_workflows.py

## Tests to add
- `tests/test_ci_workflows.py`: `test_uia_wrapper_generated_before_pyinstaller`, `test_spec_collects_comtypes`, `test_selftest_skips_uia_off_windows`, `test_selftest_fails_when_uia_wrapper_missing`.

## Ready-to-paste prompt
```
Do card 111 (docs/tasks/111-package-ui-automation.md). Follow CLAUDE.md and the playbook, and use the developer agent (devops role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/111-package-ui-automation.md (not CHANGELOG.md, not the board),
and open a PR titled "build: Windows build ships the UI Automation wrapper (card 111)".
```
