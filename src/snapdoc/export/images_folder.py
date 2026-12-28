"""The screenshots folder that goes with a Markdown or JSON report (no Qt).

Each report gets its own folder, `<report file name>_<format>_images`, so saving a second
report in the same place never replaces the first one's screenshots.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

# A file name may be about 255 long. This leaves room for the folder's ending, and keeps
# the full path to a screenshot shorter on Windows, which limits that too.
MAX_NAME_BYTES = 100
_OWN_IMAGE = re.compile(r"step_[0-9]+\.png")


def images_folder_name(report: Path, fmt: str) -> str:
    """Folder name for the report file `report`, exported as `fmt` ("md" or "json").

    Different report names always give different names, also on Windows, which ignores
    capitals. So characters are never replaced ("a b" and "a_b" stay two folders): the
    report's own name is already one the file system accepts.
    """
    if report.suffix == f".{fmt}":
        return f"{_short(report.stem)}_{fmt}_images"
    # An unusual or missing extension ("report", "report.MD"): keep the whole name, and end
    # differently, so it can't meet the folder of "report.md".
    return f"{_short(report.name)}_images_{fmt}"


def _short(name: str) -> str:
    """`name`, or for a very long one its start plus a fingerprint of the whole name.

    A shortened name is always longer than MAX_NAME_BYTES, so it can't equal a name that
    was short enough to keep.
    """
    raw = name.encode("utf-8", "surrogatepass")
    if len(raw) <= MAX_NAME_BYTES:
        return name
    start = name
    while len(start.encode("utf-8", "surrogatepass")) > MAX_NAME_BYTES:
        start = start[:-1]
    return f"{start}~{hashlib.sha256(raw).hexdigest()[:16]}"


def clear_step_images(folder: Path) -> None:
    """Delete the screenshots of an earlier, longer export: files named step_<digits>.png only."""
    if not folder.is_dir():
        return
    for path in folder.iterdir():
        if _OWN_IMAGE.fullmatch(path.name) and path.is_file():
            path.unlink()
