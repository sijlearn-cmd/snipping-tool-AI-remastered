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


def _now() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def new_id() -> str:
    return uuid.uuid4().hex[:12]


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
    extra: dict[str, Any] = field(default_factory=dict)  # room for future per-step fields (status, notes)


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
    template: str = "standard"  # id of a ReportTemplate (snapdoc.export.templates)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> ReportSettings:
        # Ignore unknown keys so older/newer session files still load.
        known = {k: v for k, v in (d or {}).items() if k in cls.__dataclass_fields__}
        return cls(**known)
