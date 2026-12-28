"""JSON export: a .json file plus its own images folder next to it (ADR 0002, schema version 1).

For programs, not people: a team's scripts can read the steps, results and screenshots
without parsing a document. Screenshots are saved already rendered (marks applied) as
step_01.png, ... in `<report name>_json_images/`; marks appear only as a count, and no
full file paths, host name or user name are written.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from snapdoc import __version__
from snapdoc.env_info import env_rows
from snapdoc.export.common import prepared_images as _prepared_images
from snapdoc.export.common import step_heading, step_status
from snapdoc.export.images_folder import clear_step_images, images_folder_name
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import STEP_STATUSES, ReportSettings, Step

SCHEMA_VERSION = 1


def _snake(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def _note(step: Step, key: str) -> str | None:
    text = str(step.extra.get(key) or "").strip()
    return text or None


def _summary(steps: list[Step]) -> dict[str, int]:
    counts = {k: 0 for k in STEP_STATUSES}
    for step in steps:
        status = step_status(step)
        if status:
            counts[status] += 1
    return {
        "steps": len(steps),
        "passed": counts["pass"],
        "failed": counts["fail"],
        "blocked": counts["blocked"],
        "not_set": len(steps) - sum(counts.values()),
    }


def _report(s: ReportSettings) -> dict[str, Any]:
    return {
        "title": s.title,
        "test_case_id": s.test_case_id,
        "tester": s.tester,
        "environment": s.environment,
        "description": s.description,
        "template": s.template,
        "header": s.header_text,
        "footer": s.footer_text,
        "watermark": s.watermark_text if s.watermark_on and s.watermark_text.strip() else None,
    }


def _step_dict(i: int, step: Step, s: ReportSettings, folder: str) -> dict[str, Any]:
    return {
        "number": i,
        "id": step.id,
        "caption": step.caption,
        "heading": step_heading(i, step),
        "captured_at": step.captured_at if s.show_timestamps and step.captured_at else None,
        "status": step_status(step),
        "expected": _note(step, "expected"),
        "actual": _note(step, "actual"),
        "marks": len(step.annotations),
        "image": f"{folder}/step_{i:02d}.png",
    }


def export_json(
    steps: list[Step], settings: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write the .json file and its images folder. Returns out_path.

    `template` is accepted so every exporter has the same signature; only its id
    (`settings.template`) is written. The file is written to a temporary name and
    renamed, so a script reading it never sees half a file.
    """
    s = settings
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    folder = images_folder_name(out, "json")
    img_dir = out.parent / folder
    if steps:
        img_dir.mkdir(exist_ok=True)
    clear_step_images(img_dir)

    data: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "generator": {"name": "SnapDoc", "version": __version__},
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "report": _report(s),
        "system": {_snake(k): v for k, v in env_rows()} if s.include_env_info else {},
        "summary": _summary(steps),
        "steps": [],
    }
    with _prepared_images(steps) as images:
        for i, (step, img) in enumerate(zip(steps, images, strict=True), 1):
            shutil.copyfile(img, img_dir / f"step_{i:02d}.png")
            data["steps"].append(_step_dict(i, step, s, folder))

    tmp = out.with_name(out.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, out)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return out_path
