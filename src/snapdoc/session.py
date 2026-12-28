"""Saving and loading a capture session (a folder of PNGs + session.json).

No GUI code here, so it is easy to test and reuse. The GUI calls these
functions every time something changes (autosave).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

from snapdoc import APP_NAME
from snapdoc.imaging import ANNOTATIONS, OPERATIONS
from snapdoc.model import ReportSettings, Step

SESSION_FILE = "session.json"
BACKUP_FILE = "session.json.bak"
# Version history of session.json:
#   1: steps had file, caption, captured_at
#   2: + id, annotations, operations, extra   (version-1 files still load: missing keys get defaults)
FORMAT_VERSION = 2


class SessionError(Exception):
    """A session folder could not be read."""


@dataclass
class HiddenStep:
    """A saved step whose screenshot file is missing. It is not shown, but it is written back."""

    entry: dict  # exactly what session.json held, so nothing is lost or rewritten
    after: tuple[str, ...]  # ids of the shown steps that came before it, in order


@dataclass
class Session:
    folder: Path
    settings: ReportSettings = field(default_factory=ReportSettings)
    steps: list[Step] = field(default_factory=list)
    missing_files: list[str] = field(default_factory=list)  # filled on load
    hidden: list[HiddenStep] = field(default_factory=list)  # filled on load


def default_base_dir() -> Path:
    return Path.home() / "Documents" / APP_NAME


def new_session_dir(base_dir: Path) -> Path:
    d = base_dir / "sessions" / dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    # Two sessions in the same second would clash, so add a suffix if needed.
    candidate, n = d, 1
    while candidate.exists():
        n += 1
        candidate = d.with_name(f"{d.name}_{n}")
    candidate.mkdir(parents=True)
    return candidate


def is_session_dir(folder: Path) -> bool:
    return (folder / SESSION_FILE).exists() or (folder / BACKUP_FILE).exists()


def save_image(folder: Path, img: Image.Image) -> Path:
    """Store a screenshot as lossless PNG at its full native resolution."""
    path = folder / f"step_{dt.datetime.now():%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:8]}.png"
    # PNG is lossless, so small text in screenshots stays crisp. compress_level only
    # changes file size and speed, never the pixels.
    img.save(path, "PNG", compress_level=6)
    return path


def step_to_dict(step: Step) -> dict:
    return {
        # Store the file name, not the full path, so a session folder can be moved or copied.
        "file": Path(step.image_path).name,
        "id": step.id,
        "caption": step.caption,
        "captured_at": step.captured_at,
        "annotations": [a.to_dict() for a in step.annotations],
        "operations": [o.to_dict() for o in step.operations],
        "extra": step.extra,
    }


def step_from_dict(d: dict, folder: Path) -> Step:
    step = Step(
        str(folder / d["file"]),
        d.get("caption", ""),
        d.get("captured_at", ""),
        annotations=[ANNOTATIONS.from_dict(a) for a in d.get("annotations", [])],
        operations=[OPERATIONS.from_dict(o) for o in d.get("operations", [])],
        extra=dict(d.get("extra", {})),
    )
    if d.get("id"):
        step.id = d["id"]
    return step


def _steps_to_dicts(session: Session) -> list[dict]:
    """The shown steps, with each hidden entry after the nearest earlier step that still exists."""
    shown = {s.id for s in session.steps}
    follows: dict[str | None, list[dict]] = {}  # step id (None = the start) -> hidden entries
    for h in session.hidden:
        anchor = next((i for i in reversed(h.after) if i in shown), None)
        follows.setdefault(anchor, []).append(h.entry)
    out = list(follows.get(None, []))
    for s in session.steps:
        out.append(step_to_dict(s))
        out.extend(follows.get(s.id, []))
    return out


def to_dict(session: Session) -> dict:
    return {
        "app": APP_NAME,
        "version": FORMAT_VERSION,
        "settings": session.settings.to_dict(),
        "steps": _steps_to_dicts(session),
    }


def save(session: Session) -> None:
    """Write session.json atomically and keep the previous copy as a backup.

    Atomic = write to a temporary file first, then rename it over the old one.
    A crash or power cut mid-write can then never leave a half-written file.
    """
    folder = session.folder
    target = folder / SESSION_FILE
    tmp = folder / (SESSION_FILE + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(to_dict(session), f, indent=2)
        f.flush()
        os.fsync(f.fileno())  # make sure the bytes are really on disk
    if target.exists():
        os.replace(target, folder / BACKUP_FILE)
    os.replace(tmp, target)


def _read_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("not a JSON object")
    return data


def load(folder: Path) -> Session:
    """Read a session folder. Falls back to the backup if session.json is damaged."""
    folder = Path(folder)
    data = None
    errors = []
    for name in (SESSION_FILE, BACKUP_FILE):
        p = folder / name
        if not p.exists():
            continue
        try:
            data = _read_json(p)
            break
        except (OSError, ValueError) as e:
            errors.append(f"{name}: {e}")
    if data is None:
        raise SessionError(f"No readable session in {folder}" + (f" ({'; '.join(errors)})" if errors else ""))

    session = Session(folder=folder, settings=ReportSettings.from_dict(data.get("settings")))
    for s in data.get("steps", []):
        p = folder / s.get("file", "")
        if not s.get("file") or not p.exists():
            session.missing_files.append(s.get("file", "?"))
            session.hidden.append(HiddenStep(s, tuple(x.id for x in session.steps)))
            continue
        session.steps.append(step_from_dict(s, folder))
    return session
