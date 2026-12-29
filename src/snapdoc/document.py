"""The open capture session as one object: its folder, report settings and ordered steps.

All changes to steps go through these methods (add, remove, move, caption, annotate...),
so the GUI never edits lists directly. That keeps the rules in one Qt-free place,
easy to test, and lets a future undo/redo or a web UI reuse it unchanged.
"""

from __future__ import annotations

import copy
from dataclasses import fields, replace
from pathlib import Path
from typing import Any, cast

from PIL import Image

from snapdoc import session
from snapdoc.colours import normalise
from snapdoc.history import History
from snapdoc.imaging.annotations import Annotation, next_badge_number
from snapdoc.imaging.hit import moved
from snapdoc.imaging.operations import Crop, Operation
from snapdoc.model import CAPTION_SOURCE_KEY, STEP_NOTE_KEYS, STEP_STATUSES, ReportSettings, Step, new_id


class Document:
    def __init__(self, folder: Path, settings: ReportSettings | None = None, steps: list[Step] | None = None):
        self.folder = Path(folder)
        self.settings = settings or ReportSettings()
        self.steps: list[Step] = list(steps or [])
        self.missing_files: list[str] = []
        self.hidden: list[session.HiddenStep] = []  # screenshot missing: not shown, still saved
        self.history = History()  # undo/redo of marks; in memory only
        # one batch of (old position, step) per delete, newest last; in memory only
        self._removed: list[list[tuple[int, Step]]] = []

    # ---------- creating / opening / saving ----------
    @classmethod
    def new(cls, base_dir: Path, carry_over: ReportSettings | None = None) -> Document:
        """A new empty session. Tester, environment, header and footer carry over from carry_over."""
        settings = ReportSettings()
        if carry_over:
            for name in ("tester", "environment", "header_text", "footer_text", "template"):
                setattr(settings, name, getattr(carry_over, name))
        return cls(session.new_session_dir(base_dir), settings)

    @classmethod
    def open(cls, folder: Path) -> Document:
        """Raises session.SessionError if the folder can't be read."""
        loaded = session.load(folder)
        doc = cls(loaded.folder, loaded.settings, loaded.steps)
        doc.missing_files = loaded.missing_files
        doc.hidden = loaded.hidden
        return doc

    def save(self) -> None:
        session.save(session.Session(self.folder, self.settings, self.steps, hidden=self.hidden))

    # ---------- reading ----------
    def get(self, step_id: str) -> Step:
        for s in self.steps:
            if s.id == step_id:
                return s
        raise KeyError(step_id)

    def index(self, step_id: str) -> int:
        return self.steps.index(self.get(step_id))

    def ids(self) -> list[str]:
        return [s.id for s in self.steps]

    # ---------- changing ----------
    def add_image(self, img: Image.Image, caption: str = "", source: dict[str, str] | None = None) -> Step:
        """Store the screenshot as a lossless PNG in the session folder and append a step.

        `source` ({"kind", "name"}) records the control the caption was written from (session only).
        """
        path = session.save_image(self.folder, img)
        step = Step(str(path), caption)
        if source:
            step.extra[CAPTION_SOURCE_KEY] = dict(source)
        self.steps.append(step)
        return step

    def duplicate(self, step_id: str) -> Step:
        """Insert a copy right after the step: new id, copied PNG, same caption, marks, operations and notes."""
        src = self.get(step_id)
        with Image.open(src.image_path) as im:
            path = session.save_image(self.folder, im)  # PNG is lossless, so the copy is pixel-identical
        twin = replace(
            src,
            image_path=str(path),
            id=new_id(),
            annotations=copy.deepcopy(src.annotations),
            operations=copy.deepcopy(src.operations),
            extra=copy.deepcopy(src.extra),
        )
        self.steps.insert(self.index(step_id) + 1, twin)
        return twin

    def replace_image(self, step_id: str, img: Image.Image) -> None:
        """Swap the screenshot, keeping caption, status, notes and position.

        Marks and the crop are cleared when the new image has a different size (their pixels no
        longer apply); a resize is only a size limit, so it stays. "Size" is that of the stored
        screenshots, before any operation.
        The old PNG stays on disk as a backup, like removed steps.
        If the old PNG is gone, its size is unknown: the marks are kept, so a redaction is never
        dropped silently, and the crop is cleared, so it can't cut the new picture to a sliver.
        """
        step = self.get(step_id)
        try:
            with Image.open(step.image_path) as old:
                old_size = old.size
        except FileNotFoundError:
            old_size = None
        step.image_path = str(session.save_image(self.folder, img))
        if old_size == img.size:
            return
        step.operations = [op for op in step.operations if not isinstance(op, Crop)]
        if old_size is not None:
            self.history.forget(step_id)
            step.annotations = []

    def remove(self, step_ids: list[str]) -> None:
        """Remove steps from the report. Their PNG files stay on disk as a backup."""
        drop = set(step_ids)
        batch = [(i, s) for i, s in enumerate(self.steps) if s.id in drop]
        if batch:
            self._removed.append(batch)
        self.steps = [s for s in self.steps if s.id not in drop]
        for step_id in drop:
            self.history.forget(step_id)

    @property
    def can_restore(self) -> bool:
        return bool(self._removed)

    def restore_removed(self) -> list[str]:
        """Put the last removed steps back at their old positions. Returns their ids ([] if none)."""
        if not self._removed:
            return []
        batch = self._removed.pop()
        for i, step in batch:  # ascending, so each old position is right again
            self.steps.insert(i, step)
        return [step.id for _, step in batch]

    def move(self, step_id: str, delta: int) -> bool:
        """Move a step up (delta<0) or down. Returns False if it is already at the edge."""
        i = self.index(step_id)
        j = i + delta
        if not 0 <= j < len(self.steps):
            return False
        self.steps.insert(j, self.steps.pop(i))
        return True

    def reorder(self, step_ids: list[str]) -> None:
        """Apply a new order (e.g. after drag-and-drop). Must contain exactly the current ids."""
        if sorted(step_ids) != sorted(self.ids()):
            raise ValueError("reorder needs exactly the current step ids")
        by_id = {s.id: s for s in self.steps}
        self.steps = [by_id[i] for i in step_ids]

    def set_caption(self, step_id: str, caption: str) -> None:
        """Set the caption. A different text means the tester took over, so the caption source is dropped."""
        step = self.get(step_id)
        if caption != step.caption:
            step.extra.pop(CAPTION_SOURCE_KEY, None)
        step.caption = caption

    def caption_source(self, step_id: str) -> dict[str, str] | None:
        """The control the caption was written from, or None (never exported)."""
        return self.get(step_id).extra.get(CAPTION_SOURCE_KEY)

    def record_snapshot(self, step_id: str) -> None:
        """Save the step's marks for Undo. Call this just BEFORE any change to them (add, restyle...)."""
        self.history.push(step_id, self.get(step_id).annotations)

    def undo(self, step_id: str) -> bool:
        """Step the marks back one edit. False if there is nothing to undo."""
        step = self.get(step_id)
        old = self.history.undo(step_id, step.annotations)
        if old is not None:
            step.annotations = old
        return old is not None

    def redo(self, step_id: str) -> bool:
        """Re-apply an undone edit. False if there is nothing to redo."""
        step = self.get(step_id)
        new = self.history.redo(step_id, step.annotations)
        if new is not None:
            step.annotations = new
        return new is not None

    def add_annotation(self, step_id: str, annotation: Annotation) -> None:
        self.record_snapshot(step_id)
        self.get(step_id).annotations.append(annotation)

    def add_annotations(self, step_id: str, annotations: list[Annotation]) -> None:
        """Add several marks as ONE undo step. An empty list changes nothing and records nothing."""
        if not annotations:
            return
        self.record_snapshot(step_id)
        self.get(step_id).annotations.extend(annotations)

    def move_annotation(self, step_id: str, index: int, dx: int, dy: int) -> None:
        """Shift one mark by (dx, dy) screenshot pixels. Unknown kinds are left alone."""
        marks = self.get(step_id).annotations
        mark = marks[index]
        if isinstance(mark, Annotation):
            self.record_snapshot(step_id)
            marks[index] = moved(mark, dx, dy)

    def restyle_annotation(
        self, step_id: str, index: int, color: str | None = None, width: int | None = None
    ) -> bool:
        """Change the colour and/or line width of one mark; only fields the mark has are touched.

        A Highlight has a colour but no width; a Redact has neither. Returns True if anything changed.
        """
        marks = self.get(step_id).annotations
        mark = marks[index]
        if not isinstance(mark, Annotation):
            return False
        m = cast(Any, mark)  # every mark is a dataclass; the base class doesn't say so
        have = {f.name for f in fields(m)}
        changes: dict[str, object] = {}
        if color is not None and "color" in have:
            changes["color"] = normalise(color)
        if width is not None and "width" in have:
            changes["width"] = max(1, int(width))
        if not changes or all(getattr(m, k) == v for k, v in changes.items()):
            return False
        self.record_snapshot(step_id)
        marks[index] = replace(m, **changes)
        return True

    def remove_annotation(self, step_id: str, index: int) -> None:
        """Delete one mark. The step itself and its other marks stay."""
        self.record_snapshot(step_id)
        del self.get(step_id).annotations[index]

    def next_badge_number(self, step_id: str) -> int:
        """The number the next step badge on this step should show (1, 2, 3...; saved with the marks)."""
        return next_badge_number(self.get(step_id).annotations)

    def clear_annotations(self, step_id: str) -> None:
        self.record_snapshot(step_id)
        self.get(step_id).annotations.clear()

    def set_operations(self, step_id: str, operations: list[Operation]) -> None:
        self.get(step_id).operations = list(operations)

    def set_status(self, step_id: str, status: str | None) -> None:
        """Mark a step "pass", "fail" or "blocked"; None or "" clears it."""
        extra = self.get(step_id).extra
        if not status:
            extra.pop("status", None)
        elif status in STEP_STATUSES:
            extra["status"] = status
        else:
            raise ValueError(f"unknown status {status!r}; use one of {STEP_STATUSES}")

    def set_note(self, step_id: str, key: str, text: str) -> None:
        """Set the "expected" or "actual" note of a step; empty text removes it."""
        if key not in STEP_NOTE_KEYS:
            raise ValueError(f"unknown note {key!r}; use one of {STEP_NOTE_KEYS}")
        extra = self.get(step_id).extra
        if text:
            extra[key] = text
        else:
            extra.pop(key, None)
