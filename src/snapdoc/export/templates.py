"""Report templates: the *look* of a report (page size, orientation, margins, colours, fonts).

Templates are data, not code. The exporters read every layout value from here
instead of hard-coding it, so a new look = a new ReportTemplate, with no change
to the export code. Users can also drop a JSON file in Documents/SnapDoc/templates/,
for example `my-company.json`:

    {"id": "acme", "name": "ACME (A4)", "page_size": "a4", "accent": "#C62828"}

Missing keys fall back to the defaults below.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path

log = logging.getLogger(__name__)

PAGE_SIZES_IN = {"letter": (8.5, 11.0), "a4": (8.27, 11.69)}


@dataclass(frozen=True)
class ReportTemplate:
    id: str
    name: str
    page_size: str = "letter"  # "letter" or "a4"
    orientation: str = "portrait"  # "portrait" or "landscape"
    margin_side_in: float = 1.0
    margin_top_in: float = 0.9  # also used for the bottom margin
    accent: str = "#1F4E8C"  # headings
    muted: str = "#666666"  # header, footer, timestamps
    table_fill: str = "#EEF2F8"  # label column of the summary table
    table_border: str = "#C9D3E3"
    status_pass: str = "#2E7D32"  # PASS label (green)
    status_fail: str = "#C62828"  # FAIL label (red)
    status_blocked: str = "#B26A00"  # BLOCKED label (amber)
    font_docx: str = "Calibri"
    font_pdf: str = "NotoSans"  # or "Helvetica", "Times-Roman", "Courier"; missing letters use Noto fonts
    max_upscale: float = 1.5  # small screenshots are enlarged at most this much (keeps them sharp)
    logo: str = ""  # path to a logo image; relative paths in a user JSON resolve against its folder
    logo_height_in: float = 0.5  # logo in the page header
    cover_logo_height_in: float = 1.2  # logo on the cover page
    pair_gap_in: float = 0.25  # gap between two screenshots on one page

    def page_size_in(self) -> tuple[float, float]:
        w, h = PAGE_SIZES_IN.get(self.page_size, PAGE_SIZES_IN["letter"])
        return (h, w) if self.orientation == "landscape" else (w, h)

    def content_size_in(self) -> tuple[float, float]:
        w, h = self.page_size_in()
        return w - 2 * self.margin_side_in, h - 2 * self.margin_top_in

    def to_dict(self) -> dict:
        return asdict(self)


STANDARD = ReportTemplate("standard", "Standard (Letter)")
BUILTIN: dict[str, ReportTemplate] = {
    t.id: t
    for t in (
        STANDARD,
        replace(STANDARD, id="a4", name="Standard (A4)", page_size="a4"),
        replace(
            STANDARD,
            id="landscape",
            name="Landscape (wide screenshots)",
            orientation="landscape",
            margin_side_in=0.7,
            margin_top_in=0.7,
        ),
        replace(
            STANDARD,
            id="navy_sky",
            name="Navy and sky (Letter)",
            accent="#003057",  # navy headings, 13.5 : 1 on white
            table_fill="#E6F4FB",
            table_border="#0076BC",  # brand blue, decorative
            muted="#5C5D60",  # 6.6 : 1 on white
        ),
        replace(
            STANDARD, id="compact", name="Compact (small margins)", margin_side_in=0.5, margin_top_in=0.6
        ),
    )
}


def from_dict(d: dict) -> ReportTemplate:
    names = {f.name for f in fields(ReportTemplate)}
    data = {k: v for k, v in d.items() if k in names}
    if not data.get("id"):
        raise ValueError("template needs an 'id'")
    data.setdefault("name", data["id"])
    return replace(STANDARD, **data)


def load_user_templates(folder: Path | None) -> dict[str, ReportTemplate]:
    """Read *.json templates from a folder. Broken files are skipped and logged, never fatal."""
    found: dict[str, ReportTemplate] = {}
    if not folder or not Path(folder).is_dir():
        return found
    for p in sorted(Path(folder).glob("*.json")):
        try:
            t = from_dict(json.loads(p.read_text(encoding="utf-8")))
            if t.logo and not Path(t.logo).is_absolute():
                t = replace(t, logo=str((p.parent / t.logo).resolve()))
            found[t.id] = t
        except (OSError, ValueError, TypeError) as e:
            log.warning("Skipping template %s: %s", p.name, e)
    return found


def available(user_folder: Path | None = None) -> dict[str, ReportTemplate]:
    """Built-in templates plus the user's own (a user template may replace a built-in one)."""
    return {**BUILTIN, **load_user_templates(user_folder)}


def get(template_id: str, user_folder: Path | None = None) -> ReportTemplate:
    """The template with this id, or Standard if it doesn't exist (e.g. a deleted user template)."""
    return available(user_folder).get(template_id, STANDARD)
