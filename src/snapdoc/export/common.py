"""Helpers shared by every export format (DRY: written once, used by docx and pdf)."""

from __future__ import annotations

import datetime as _dt
import logging
import re
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from PIL import Image

from snapdoc.env_info import env_rows
from snapdoc.export import templates
from snapdoc.export.image_quality import prepare_file
from snapdoc.export.templates import ReportTemplate
from snapdoc.imaging.render import rendered_path
from snapdoc.model import STEP_NOTE_KEYS, STEP_STATUSES, ReportSettings, Step

log = logging.getLogger(__name__)

DEFAULT_TITLE = "Test Evidence Report"


def info_rows(s: ReportSettings, steps: list[Step]) -> list[tuple[str, str]]:
    """The key/value rows of the summary table on the first page."""
    rows = [("Date", _dt.date.today().strftime("%B %d, %Y"))]
    if s.test_case_id:
        rows.append(("Test case ID", s.test_case_id))
    if s.tester:
        rows.append(("Tester", s.tester))
    if s.environment:
        rows.append(("Environment", s.environment))
    if s.include_env_info:
        rows.extend(env_rows())
    rows.append(("Steps", str(len(steps))))
    summary = status_summary(steps)
    if summary:
        rows.append(("Result", summary))
    return rows


def step_status(step: Step) -> str | None:
    """The step's result ("pass", "fail", "blocked"), or None when not set (or unknown)."""
    status = step.extra.get("status")
    return status if status in STEP_STATUSES else None


def status_summary(steps: list[Step]) -> str | None:
    """'4 passed, 1 failed, 0 blocked', or None when no step has a status (report unchanged)."""
    counts = {k: 0 for k in STEP_STATUSES}
    for step in steps:
        status = step_status(step)
        if status:
            counts[status] += 1
    if not any(counts.values()):
        return None
    return f"{counts['pass']} passed, {counts['fail']} failed, {counts['blocked']} blocked"


def step_notes(step: Step) -> list[tuple[str, str]]:
    """[("Expected", ...), ("Actual", ...)] for the notes that are filled in."""
    notes = []
    for key in STEP_NOTE_KEYS:
        text = str(step.extra.get(key) or "").strip()
        if text:
            notes.append((key.capitalize(), text))
    return notes


def status_lines_height_in(step: Step, chars_per_line: int = 80) -> float:
    """Rough height (inches) of the status label and notes, so the screenshot shrinks to fit.

    Without this, a full-page screenshot under three extra lines spills onto a blank page.
    """
    lines = 1 if step_status(step) else 0
    lines += sum(1 + len(f"{k}: {v}") // chars_per_line for k, v in step_notes(step))
    return 0.3 * lines


def status_color(t: ReportTemplate, status: str) -> str:
    """Colour of a PASS/FAIL/BLOCKED label, read from the template (templates are data)."""
    return str(getattr(t, f"status_{status}"))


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


def logo_file(settings: ReportSettings, template: ReportTemplate) -> Path | None:
    """The logo to draw, or None. The report's own logo wins over the template's.

    Never raises: a missing, unreadable or non-image file is logged and skipped.
    """
    chosen = settings.logo_path or template.logo
    if not chosen:
        return None
    path = Path(chosen)
    try:
        if not path.is_file():
            raise OSError("not a file")
        with Image.open(path) as img:
            img.verify()
    except Exception as e:  # noqa: BLE001 - any failure just means "no logo"
        log.warning("Ignoring logo %s: %s", path, e)
        return None
    return path


def logo_size_in(px_size: tuple[int, int], height_in: float, max_width_in: float) -> tuple[float, float]:
    """Logo size in inches: `height_in` tall, but never wider than `max_width_in` (shape kept)."""
    w_px, h_px = px_size
    if w_px <= 0 or h_px <= 0:
        return 0.0, 0.0
    width = height_in * w_px / h_px
    if width > max_width_in:
        return max_width_in, max_width_in * h_px / w_px
    return width, height_in


def step_pages(n: int, per_page: int) -> list[list[int]]:
    """Group step indexes into pages: pairs when per_page is 2, otherwise one step per page."""
    size = 2 if per_page == 2 else 1
    return [list(range(i, min(i + size, n))) for i in range(0, n, size)]


@contextmanager
def prepared_images(steps: list[Step], quality: str = "original") -> Iterator[list[str]]:
    """Image files to embed, one per step, with annotations and operations applied.

    Marks and redaction are drawn at full size first, then the picture is shrunk to `quality`
    (see image_quality.py). `original` (the default) leaves every file unchanged.
    Rendered and shrunk copies live in a temporary folder that is deleted after the export.
    """
    with tempfile.TemporaryDirectory(prefix="snapdoc-export-") as tmp:
        work = Path(tmp)
        yield [str(prepare_file(Path(rendered_path(step, work)), quality, work)) for step in steps]


def resolve_template(settings: ReportSettings, template: ReportTemplate | None) -> ReportTemplate:
    return template or templates.get(settings.template)
