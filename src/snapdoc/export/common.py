"""Helpers shared by every export format (DRY: written once, used by docx and pdf)."""

from __future__ import annotations

import datetime as _dt
import re

from snapdoc.model import ReportSettings, Step

DEFAULT_TITLE = "Test Evidence Report"


def info_rows(s: ReportSettings, steps: list[Step]) -> list[tuple[str, str]]:
    """The key/value rows of the summary table on the first page."""
    rows = [("Date", _dt.date.today().strftime("%B %d, %Y"))]
    if s.tester:
        rows.append(("Tester", s.tester))
    if s.environment:
        rows.append(("Environment", s.environment))
    rows.append(("Steps", str(len(steps))))
    return rows


def step_heading(i: int, step: Step) -> str:
    return f"Step {i}" + (f": {step.caption}" if step.caption else "")


def safe_filename(name: str) -> str:
    """Remove characters Windows doesn't allow in file names."""
    return re.sub(r'[<>:"/\\|?*]+', "_", name).strip() or "report"
