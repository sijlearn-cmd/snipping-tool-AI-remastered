"""Helpers shared by every export format (DRY: written once, used by docx and pdf)."""

from __future__ import annotations

import datetime as _dt
import re
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from snapdoc.export import templates
from snapdoc.export.templates import ReportTemplate
from snapdoc.imaging.render import rendered_path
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


SCREEN_DPI = 96  # a screenshot pixel is shown at this size when "not scaled"


def fit_image(
    px_size: tuple[int, int], box_in: tuple[float, float], max_upscale: float = 1.5
) -> tuple[float, float]:
    """Size (inches) to show an image: as big as fits in the box, keeping its shape.

    Small images are enlarged at most `max_upscale` times their natural size, because
    blowing up a tiny dialog to full page width makes it blurry.
    """
    w_px, h_px = px_size
    natural_w, natural_h = w_px / SCREEN_DPI, h_px / SCREEN_DPI
    scale = min(box_in[0] / natural_w, box_in[1] / natural_h, max_upscale)
    return natural_w * scale, natural_h * scale


@contextmanager
def prepared_images(steps: list[Step]) -> Iterator[list[str]]:
    """Image files to embed, one per step, with annotations and operations applied.

    Rendered copies live in a temporary folder that is deleted after the export.
    """
    with tempfile.TemporaryDirectory(prefix="snapdoc-export-") as tmp:
        yield [rendered_path(step, Path(tmp)) for step in steps]


def resolve_template(settings: ReportSettings, template: ReportTemplate | None) -> ReportTemplate:
    return template or templates.get(settings.template)
