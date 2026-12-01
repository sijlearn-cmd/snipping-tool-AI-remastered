"""Middle panel: preview of the selected step, its caption, and the editing tools.

Shows one Step (with its annotations drawn) and reports edits through signals;
the main window applies them to the Document.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from snapdoc.gui.preview import ZOOM_STEP, Preview
from snapdoc.gui.qt_utils import pil_to_pixmap
from snapdoc.gui.tools import RectTool, default_tools
from snapdoc.imaging.render import render_step
from snapdoc.model import Step


class StepEditor(QWidget):
    captionEdited = Signal(str)
    annotationAdded = Signal(object)  # Annotation for the current step
    clearAnnotations = Signal()

    def __init__(self):
        super().__init__()
        self.step: Step | None = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)

        # Tool bar: one checkable button per tool, plus "Clear marks".
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Mark up:"))
        self.tools: list[RectTool] = default_tools()
        self.tool_buttons: dict[str, QPushButton] = {}
        for tool in self.tools:
            b = QPushButton(tool.label)
            b.setCheckable(True)
            b.setToolTip(tool.tip)
            b.toggled.connect(lambda on, t=tool: self._select_tool(t if on else None))
            bar.addWidget(b)
            self.tool_buttons[tool.id] = b
        self.clear_btn = QPushButton("Clear marks")
        self.clear_btn.setToolTip("Remove all highlights and boxes from this step")
        self.clear_btn.clicked.connect(self.clearAnnotations.emit)
        bar.addWidget(self.clear_btn)
        bar.addStretch(1)
        lay.addLayout(bar)

        self.preview = Preview()
        self.preview.annotationCreated.connect(self.annotationAdded.emit)
        lay.addWidget(self.preview, 1)
        lay.addLayout(self._zoom_bar())
        self.caption = QLineEdit()
        self.caption.setPlaceholderText("Caption for this step, e.g. “Click Add to Cart”")
        self.caption.textEdited.connect(self.captionEdited.emit)
        lay.addWidget(self.caption)
        self.info = QLabel("")
        self.info.setStyleSheet("color:#777")
        lay.addWidget(self.info)
        self.set_step(None)

    def _zoom_bar(self) -> QHBoxLayout:
        """−  100 %  +   Fit   100%   under the preview, plus their keyboard shortcuts."""
        bar = QHBoxLayout()
        bar.addStretch(1)
        pv = self.preview
        actions = {
            "out": ("−", "Zoom out (Ctrl+-)", lambda: pv.zoom_by(1 / ZOOM_STEP), ["Ctrl+-"]),
            "in": ("+", "Zoom in (Ctrl+=)", lambda: pv.zoom_by(ZOOM_STEP), ["Ctrl+=", "Ctrl++"]),
            "fit": ("Fit", "Fit the whole screenshot (Ctrl+0)", pv.fit, ["Ctrl+0"]),
            "actual": ("100%", "Actual size (Ctrl+1)", pv.actual_size, ["Ctrl+1"]),
        }
        self.zoom_buttons: dict[str, QPushButton] = {}
        self.zoom_label = QLabel("100 %")
        self.zoom_label.setMinimumWidth(48)
        for key, (text, tip, fn, keys) in actions.items():
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            if key in ("out", "in"):
                b.setFixedWidth(32)
            self.zoom_buttons[key] = b
            for k in keys:
                QShortcut(QKeySequence(k), self, activated=fn)
        bar.addWidget(self.zoom_buttons["out"])
        bar.addWidget(self.zoom_label)
        for key in ("in", "fit", "actual"):
            bar.addWidget(self.zoom_buttons[key])
        pv.zoomChanged.connect(lambda z: self.zoom_label.setText(f"{round(z * 100)} %"))
        return bar

    def _select_tool(self, tool: RectTool | None) -> None:
        for tid, b in self.tool_buttons.items():  # only one tool at a time
            if tool is not None and tid != tool.id and b.isChecked():
                b.blockSignals(True)
                b.setChecked(False)
                b.blockSignals(False)
        self.preview.set_tool(tool)

    def active_tool(self) -> RectTool | None:
        return self.preview.tool

    def set_step(self, step: Step | None) -> None:
        self.step = step
        enabled = step is not None
        for w in (self.caption, self.clear_btn, *self.tool_buttons.values(), *self.zoom_buttons.values()):
            w.setEnabled(enabled)
        if step is None:
            self.preview.set_pixmap(None)
            self.caption.clear()
            self.info.setText("")
            return
        self.caption.setText(step.caption)
        self.refresh()
        self.preview.fit()  # a new step always starts at Fit

    def refresh(self) -> None:
        """Redraw the current step, including its annotations."""
        if self.step is None:
            return
        # Operations (e.g. resize) are left out here so mouse positions map 1:1 to screenshot pixels.
        img = render_step(self.step, apply_operations=False)
        self.preview.set_pixmap(pil_to_pixmap(img))
        n = len(self.step.annotations)
        marks = f"   ·   {n} mark{'s' if n != 1 else ''}" if n else ""
        self.info.setText(f"{img.width} × {img.height} px   ·   captured {self.step.captured_at}{marks}")
        self.clear_btn.setEnabled(n > 0)

    def set_watermark(self, text: str | None) -> None:
        self.preview.set_watermark(text)
