"""Turn a Step into the image that appears in the report: original + annotations + operations."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from snapdoc.imaging.annotations import draw_all
from snapdoc.imaging.operations import apply_all
from snapdoc.model import Step


def has_edits(step: Step) -> bool:
    return bool(step.annotations or step.operations)


def render_step(step: Step, apply_operations: bool = True) -> Image.Image:
    with Image.open(step.image_path) as im:
        img = im.convert("RGB")
    img = draw_all(img, step.annotations)
    return apply_all(img, step.operations) if apply_operations else img


def rendered_path(step: Step, workdir: Path) -> str:
    """Path of the image to put in the report.

    Unedited steps use the original file directly (fast, full resolution);
    edited ones are rendered to a PNG in workdir.
    """
    if not has_edits(step):
        return step.image_path
    out = Path(workdir) / f"{step.id}.png"
    render_step(step).save(out, "PNG")
    return str(out)
