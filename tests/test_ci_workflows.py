"""CI has two tiers: fast checks on pull requests, everything on main and the merge train's batch.

These tests keep that shape, so a later edit can't quietly bring back the double runs
(push + pull_request) or a Windows build on every pull request push.
"""

import logging
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
FULL_BRANCHES = ["main", "integration/**"]


def _load(name: str) -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    # YAML reads the bare key `on` as the boolean True.
    data["on"] = data.pop(True)
    return data


def test_tests_push_runs_only_on_main_and_batch_branches() -> None:
    on = _load("tests.yml")["on"]
    assert on["push"]["branches"] == FULL_BRANCHES
    assert "workflow_dispatch" in on


def test_tests_pull_requests_skip_docs_only_changes_and_rerun_when_ready() -> None:
    pr = _load("tests.yml")["on"]["pull_request"]
    assert "ready_for_review" in pr["types"]
    assert "**/*.md" in pr["paths-ignore"]
    assert "changes/**" in pr["paths-ignore"]


def test_tests_pull_requests_get_the_fast_tier() -> None:
    jobs = _load("tests.yml")["jobs"]
    for name in ("lint", "test"):
        assert "draft" in jobs[name]["if"]
    matrix = jobs["test"]["strategy"]["matrix"]["python-version"]
    assert "'[\"3.12\"]'" in matrix and "3.11" in matrix and "3.13" in matrix
    assert jobs["ocr"]["if"] == "github.event_name != 'pull_request'"


def test_tests_newer_run_cancels_older_one() -> None:
    concurrency = _load("tests.yml")["concurrency"]
    assert concurrency["cancel-in-progress"] is True


def test_windows_build_runs_on_main_batch_and_tags_not_pull_requests() -> None:
    data = _load("build-windows.yml")
    on = data["on"]
    assert "pull_request" not in on
    assert on["push"]["branches"] == FULL_BRANCHES
    assert on["push"]["tags"] == ["v*"]
    assert "workflow_dispatch" in on
    assert data["concurrency"]["cancel-in-progress"] is True


# Card 111: the Windows build ships the UI Automation wrapper (ADR 0006, decision 5).


def _step_index(steps: list[dict[str, Any]], text: str) -> int:
    return next(i for i, step in enumerate(steps) if text in step.get("run", ""))


def test_uia_wrapper_generated_before_pyinstaller() -> None:
    steps = _load("build-windows.yml")["jobs"]["windows"]["steps"]
    wrapper = _step_index(steps, "GetModule('UIAutomationCore.dll')")
    assert wrapper < _step_index(steps, "pyinstaller")


def test_spec_collects_comtypes() -> None:
    spec = (ROOT / "packaging" / "snapdoc.spec").read_text(encoding="utf-8")
    assert 'collect_submodules("comtypes")' in spec
    assert "hiddenimports=hidden" in spec


def test_selftest_skips_uia_off_windows() -> None:
    from snapdoc import selftest

    assert selftest.check_uia(platform="linux") is None  # no element_info needed, nothing raised


def _broken_element_info() -> SimpleNamespace:
    class NoCom:
        def close(self) -> None:
            pass

    class NoWrapper:
        def __init__(self) -> None:
            raise OSError("cannot write comtypes.gen")

    return SimpleNamespace(_ComInit=NoCom, _ComUia=NoWrapper, focused_element=lambda: None)


def test_selftest_fails_when_uia_wrapper_missing(caplog: pytest.LogCaptureFixture) -> None:
    from snapdoc import selftest
    from snapdoc.gui import app

    with pytest.raises(selftest.UiaSelfTestError, match="UI Automation"):
        selftest.check_uia(platform="win32", element_module=_broken_element_info())

    def failing_run(folder: str) -> list[Path]:
        selftest.check_uia(platform="win32", element_module=_broken_element_info())
        return []

    original = selftest.run
    selftest.run = failing_run  # type: ignore[assignment]
    try:
        with caplog.at_level(logging.ERROR):
            assert app.self_test("unused") == 1  # non-zero exit
    finally:
        selftest.run = original
    assert "UI Automation" in caplog.text


def test_selftest_passes_when_uia_wrapper_loads_and_finds_no_element() -> None:
    from snapdoc import selftest

    class Com:
        def close(self) -> None:
            pass

    fake = SimpleNamespace(_ComInit=Com, _ComUia=object, focused_element=lambda: None)
    assert "UI Automation" in (selftest.check_uia(platform="win32", element_module=fake) or "")


def test_windows_build_shows_the_app_log_when_the_self_test_fails() -> None:
    steps = _load("build-windows.yml")["jobs"]["windows"]["steps"]
    step = next(s for s in steps if s.get("name") == "Show the app log")
    assert step["if"] == "always()"
    assert steps.index(step) > _step_index(steps, "--self-test")


def test_uia_wrapper_asks_comtypes_for_the_same_com_mode_before_importing_it() -> None:
    # Card 111: the built exe failed with RPC_E_CHANGED_MODE because comtypes started COM in a
    # different mode from `_ComInit` when it was first imported.
    source = (ROOT / "src" / "snapdoc" / "element_info.py").read_text(encoding="utf-8")
    assert "sys.coinit_flags = 0x0" in source  # COINIT_MULTITHREADED, same as _ComInit
    assert source.index("sys.coinit_flags") < source.index("from comtypes.client import")
