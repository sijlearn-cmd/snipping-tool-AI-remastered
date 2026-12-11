"""CI has two tiers: fast checks on pull requests, everything on main and the merge train's batch.

These tests keep that shape, so a later edit can't quietly bring back the double runs
(push + pull_request) or a Windows build on every pull request push.
"""

from pathlib import Path
from typing import Any

import pytest

yaml = pytest.importorskip("yaml")

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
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
