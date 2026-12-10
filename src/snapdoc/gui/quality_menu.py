"""The `Quality` sub-menu of the Export button: four exclusive choices, each with a size estimate.

The choice lives in `ReportSettings.image_quality`; the menu reads it with `get_quality` and writes it
with `set_quality`, two callables the main window supplies (no settings widget involved).
Estimates are computed when the menu opens (`aboutToShow`), from at most 3 sampled steps.
"""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtGui import QAction, QActionGroup
from PySide6.QtWidgets import QMenu

from snapdoc.export.image_quality import QUALITIES, estimate_bytes
from snapdoc.imaging.render import rendered_path
from snapdoc.model import Step

TOOLTIP = "Word, PDF and HTML reports. Markdown and JSON keep the original screenshots."
SAMPLE = 3  # steps rendered and shrunk per estimate


def format_size(n: int) -> str:
    """'≈ 2.5 MB' or '≈ 800 KB' (decimal units, as Windows Explorer shows file sizes)."""
    if n >= 1_000_000:
        return f"≈ {n / 1_000_000:.1f} MB"
    return f"≈ {max(1, round(n / 1000))} KB"


class QualityMenu:
    def __init__(
        self,
        parent_menu: QMenu,
        steps: Callable[[], list[Step]],
        get_quality: Callable[[], str],
        set_quality: Callable[[str], None],
    ):
        self._steps = steps
        self._get_quality = get_quality
        self._parent_menu = parent_menu  # keeps the Python wrapper (and so the C++ menu) alive
        parent_menu.addSeparator()
        self.menu = parent_menu.addMenu("Quality")
        self.menu.setToolTip(TOOLTIP)
        group = QActionGroup(self.menu)
        group.setExclusive(True)
        self.actions: dict[str, QAction] = {}
        for q in QUALITIES.values():
            a = self.menu.addAction(q.label)
            a.setCheckable(True)
            a.setActionGroup(group)
            a.triggered.connect(lambda _checked=False, qid=q.id: set_quality(qid))
            self.actions[q.id] = a
        self.menu.aboutToShow.connect(self.refresh)

    def refresh(self) -> None:
        """Tick the current choice and show the estimates (none when there are no steps)."""
        current = self._get_quality()
        sizes = self._estimates()
        for qid, a in self.actions.items():
            label = QUALITIES[qid].label
            a.setText(f"{label}  {format_size(sizes[qid])}" if qid in sizes else label)
            a.setChecked(qid == current)

    def _estimates(self) -> dict[str, int]:
        steps = self._steps()
        if not steps:
            return {}
        step = max(1, len(steps) // SAMPLE)
        picked = steps[::step][:SAMPLE]
        with tempfile.TemporaryDirectory(prefix="snapdoc-quality-") as tmp:
            paths = [Path(rendered_path(s, Path(tmp))) for s in picked]
            scale = len(steps) / len(picked)
            return {qid: round(estimate_bytes(paths, qid, sample=len(paths)) * scale) for qid in QUALITIES}
