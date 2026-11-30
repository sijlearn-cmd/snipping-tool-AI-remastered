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
from snapdoc.model import ReportSettings, Step

SESSION_FILE = "session.json"
BACKUP_FILE = "session.json.bak"
FORMAT_VERSION = 1


class SessionError(Exception):
    """A session folder could not be read."""


@dataclass
class Session:
    folder: Path
    settings: ReportSettings = field(default_factory=ReportSettings)
    steps: list[Step] = field(default_factory=list)
    missing_files: list[str] = field(default_factory=list)  # filled on load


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


def to_dict(session: Session) -> dict:
    return {
        "app": APP_NAME,
        "version": FORMAT_VERSION,
        "settings": session.settings.to_dict(),
        # Store file names, not full paths, so a session folder can be moved or copied.
        "steps": [
            {"file": Path(s.image_path).name, "caption": s.caption, "captured_at": s.captured_at}
            for s in session.steps
        ],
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
            continue
        session.steps.append(Step(str(p), s.get("caption", ""), s.get("captured_at", "")))
    return session
