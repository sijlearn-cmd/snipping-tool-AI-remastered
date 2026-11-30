"""The data SnapDoc works with: steps (one screenshot each) and report settings.

Plain dataclasses with no GUI or file-format code, so every other module
(GUI, export, session storage, tests) can share them.
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import asdict, dataclass, field


def _now() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class Step:
    image_path: str
    caption: str = ""
    captured_at: str = field(default_factory=_now)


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

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict | None) -> ReportSettings:
        # Ignore unknown keys so older/newer session files still load.
        known = {k: v for k, v in (d or {}).items() if k in cls.__dataclass_fields__}
        return cls(**known)
