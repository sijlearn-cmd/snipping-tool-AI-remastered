"""The data SnapDoc works with: steps (one screenshot each) and report settings.

Plain dataclasses with no GUI or file-format code, so every other module
(GUI, export, session storage, tests) can share them.
"""

from __future__ import annotations

import datetime as _dt
import uuid
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # imported only for type hints, so model.py stays dependency-free
    from snapdoc.imaging.annotations import Annotation
    from snapdoc.imaging.operations import Operation
    from snapdoc.imaging.registry import Unknown


# Ids of the image-quality choices; kept in step with export/image_quality.QUALITIES by a test
# (the model must not import export).
IMAGE_QUALITY_IDS = ("original", "high", "compact", "standard")


def _now() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def new_id() -> str:
    return uuid.uuid4().hex[:12]


# Per-step test result, stored in Step.extra["status"] (no key = not set yet).
STEP_STATUSES = ("pass", "fail", "blocked")
# Optional per-step notes, stored in Step.extra[key].
STEP_NOTE_KEYS = ("expected", "actual")
# Where an auto-written caption came from: Step.extra["caption_source"] = {"kind": str, "name": str}.
# Session only: no exporter reads it (tests/test_export_privacy.py).
CAPTION_SOURCE_KEY = "caption_source"


@dataclass
class Step:
    """One screenshot in the report.

    The PNG at image_path is never modified. Edits (annotations such as boxes and
    highlights, operations such as resize) are stored here as data and applied
    at export time, so they can always be changed or removed.
    """

    image_path: str
    caption: str = ""
    captured_at: str = field(default_factory=_now)
    id: str = field(default_factory=new_id)
    annotations: list[Annotation | Unknown] = field(default_factory=list)
    operations: list[Operation | Unknown] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)  # status, expected, actual (see STEP_STATUSES)


@dataclass
class ReportSettings:
    title: str = "Test Evidence Report"
    tester: str = ""
    environment: str = ""
    description: str = ""
    header_text: str = ""
    footer_text: str = ""
    watermark_on: bool = False
    watermark_text: str = "DRAFT"
    show_timestamps: bool = True
    page_numbers: bool = True
    test_case_id: str = ""  # e.g. "TC-104"; shown in the report (card 17)
    include_env_info: bool = True  # OS, screens and SnapDoc version in the summary (card 18)
    template: str = "standard"  # id of a ReportTemplate (snapdoc.export.templates)
    cover_page: bool = False  # title page before the steps (card 28, ADR 0001)
    table_of_contents: bool = False  # list of steps after the summary
    steps_per_page: int = 1  # 1, or 2 screenshots per page
    logo_path: str = ""  # per-report logo; overrides the template's logo
    image_quality: str = "standard"  # one of IMAGE_QUALITY_IDS (card 58)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> ReportSettings:
        # Ignore unknown keys so older/newer session files still load.
        known = {k: v for k, v in (d or {}).items() if k in cls.__dataclass_fields__}
        if known.get("image_quality") not in IMAGE_QUALITY_IDS:
            known.pop("image_quality", None)  # unknown or missing: fall back to the default
        return cls(**known)
