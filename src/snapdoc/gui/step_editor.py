"""Middle panel: preview of the selected step, its caption, result and the editing tools.

Shows one Step (with its annotations drawn) and reports edits through signals;
the main window applies them to the Document.
"""

from __future__ import annotations

from PIL import ImageDraw
from PySide6.QtCore import QEvent, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from snapdoc.gui.colour_bar import ColourBar
from snapdoc.gui.preview import ZOOM_STEP, Preview
from snapdoc.gui.qt_utils import pil_to_pixmap
from snapdoc.gui.tools import SelectTool, Style, TextRequest, Tool, default_tools
from snapdoc.imaging.annotations import Annotation, Highlight, next_badge_number
from snapdoc.imaging.operations import Crop
from snapdoc.imaging.render import render_step
from snapdoc.model import STEP_NOTE_KEYS, Step

# Pass / Fail / Blocked buttons: status -> (label, tooltip, shortcut or "").
STATUS_BUTTONS = {
    "pass": ("Pass", "This step passed (Ctrl+Shift+P)", "Ctrl+Shift+P"),
    "fail": ("Fail", "This step failed (Ctrl+Shift+F)", "Ctrl+Shift+F"),
    "blocked": ("Blocked", "Could not be tested", ""),
}


def _with_crop_frame(img, crop: Crop):
    """A copy of img with a dashed frame around the crop area (screenshot pixels)."""
    img = img.copy()
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = crop.x, crop.y, crop.x + crop.w - 1, crop.y + crop.h - 1
    dash = 8
    for colour, offset in (("#000000", 0), ("#FFFFFF", dash)):  # black and white dashes stay visible
        for x in range(x1 + offset, x2, dash * 2):
            for y in (y1, y2):
                d.line([(x, y), (min(x + dash - 1, x2), y)], fill=colour, width=2)
        for y in range(y1 + offset, y2, dash * 2):
            for x in (x1, x2):
                d.line([(x, y), (x, min(y + dash - 1, y2))], fill=colour, width=2)
    return img


class TextPopup(QLineEdit):
    """The small box over the preview where a text label is typed: Enter commits, Esc cancels."""

    cancelled = Signal()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.cancelled.emit()
        else:
            super().keyPressEvent(e)


class StepEditor(QWidget):
    captionEdited = Signal(str)
    annotationAdded = Signal(object)  # Annotation for the current step
    annotationMoved = Signal(int, int, int)  # mark index, dx, dy in screenshot pixels (Select tool)
    annotationDeleted = Signal(int)  # mark index (Select tool)
    annotationRestyled = Signal(int, object, object)  # mark index, colour or None, width or None
    clearAnnotations = Signal()
    undoRequested = Signal()
    redoRequested = Signal()
    resetCrop = Signal()
    statusChanged = Signal(str)  # "pass" / "fail" / "blocked", or "" to clear
    noteEdited = Signal(str, str)  # note key ("expected" / "actual"), text

    def __init__(self):
        super().__init__()
        self.step: Step | None = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)

        # Tool bar: one checkable button per tool, plus "Clear marks".
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Mark up:"))
        self.style_ = Style()  # shared by every tool; the colour bar changes it
        self.tools: list[Tool] = default_tools(self.style_, self._next_badge_number)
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
        self.undo_btn = QPushButton("↶")
        self.undo_btn.setToolTip("Undo the last mark change (Ctrl+Z)")
        self.undo_btn.setFixedWidth(32)
        self.undo_btn.clicked.connect(self.undoRequested.emit)
        self.redo_btn = QPushButton("↷")
        self.redo_btn.setToolTip("Redo (Ctrl+Y or Ctrl+Shift+Z)")
        self.redo_btn.setFixedWidth(32)
        self.redo_btn.clicked.connect(self.redoRequested.emit)
        bar.addWidget(self.undo_btn)
        bar.addWidget(self.redo_btn)
        for key, sig in (
            ("Ctrl+Z", self.undoRequested),
            ("Ctrl+Y", self.redoRequested),
            ("Ctrl+Shift+Z", self.redoRequested),
        ):
            QShortcut(QKeySequence(key), self, activated=sig.emit)
        self.reset_crop_btn = QPushButton("Reset crop")
        self.reset_crop_btn.setToolTip("Show the whole screenshot again in the report")
        self.reset_crop_btn.clicked.connect(self.resetCrop.emit)
        bar.addWidget(self.reset_crop_btn)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.colour_bar = ColourBar(self.style_)
        lay.addWidget(self.colour_bar)
        cb = self.colour_bar
        cb.colourPicked.connect(lambda c: self._restyle_selected(color=c))
        cb.highlightPicked.connect(lambda c: self._restyle_selected(color=c, highlight=True))
        cb.widthPicked.connect(lambda w: self._restyle_selected(width=w))

        self.preview = Preview()
        self.preview.annotationCreated.connect(self._on_mark)
        self.preview.annotationMoved.connect(self.annotationMoved)
        self.preview.annotationDeleted.connect(self.annotationDeleted)
        self.preview.installEventFilter(self)  # notice selection changes
        self.text_popup = TextPopup(self.preview)
        self.text_popup.setPlaceholderText("Type a label, Enter = place, Esc = cancel")
        self.text_popup.hide()
        self.text_popup.returnPressed.connect(self._commit_text)
        self.text_popup.cancelled.connect(self._cancel_text)
        self._text_request: TextRequest | None = None
        lay.addWidget(self.preview, 1)
        lay.addLayout(self._zoom_bar())
        self.caption = QLineEdit()
        self.caption.setPlaceholderText("Caption for this step, e.g. “Click Add to Cart”")
        self.caption.textEdited.connect(self.captionEdited.emit)
        lay.addWidget(self.caption)
        lay.addLayout(self._result_bar())
        self.info = QLabel("")
        self.info.setStyleSheet("color:#777")
        lay.addWidget(self.info)
        self.set_step(None)

    def _next_badge_number(self) -> int:
        return next_badge_number(self.step.annotations) if self.step else 1

    def _on_mark(self, mark) -> None:
        """A finished mark goes on to the document; a text click first pops up the text box."""
        if isinstance(mark, TextRequest):
            self._text_request = mark
            at = self.preview.to_widget(mark.x, mark.y, 0, 0).topLeft()
            self.text_popup.move(at)
            self.text_popup.resize(240, self.text_popup.sizeHint().height())
            self.text_popup.clear()
            self.text_popup.show()
            self.text_popup.setFocus()
        else:
            self.annotationAdded.emit(mark)

    def _commit_text(self) -> None:
        request, self._text_request = self._text_request, None
        text = self.text_popup.text()
        self.text_popup.hide()
        if request and (mark := request.finish(text)):  # empty text creates nothing
            self.annotationAdded.emit(mark)

    def _cancel_text(self) -> None:
        self._text_request = None
        self.text_popup.hide()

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

    def _result_bar(self) -> QHBoxLayout:
        """Result: [Pass] [Fail] [Blocked]   Expected [....]   Actual [....]"""
        bar = QHBoxLayout()
        bar.addWidget(QLabel("Result:"))
        self.status_buttons: dict[str, QPushButton] = {}
        for status, (label, tip, key) in STATUS_BUTTONS.items():
            b = QPushButton(label)
            b.setCheckable(True)
            b.setToolTip(tip)
            b.clicked.connect(lambda _on, st=status: self._on_status_clicked(st))
            bar.addWidget(b)
            self.status_buttons[status] = b
            if key:
                QShortcut(QKeySequence(key), self, activated=b.click)
        self.notes: dict[str, QLineEdit] = {}
        for key in STEP_NOTE_KEYS:
            e = QLineEdit()
            e.setPlaceholderText(f"{key.capitalize()} result (optional)")
            e.textEdited.connect(lambda text, k=key: self.noteEdited.emit(k, text))
            bar.addWidget(e, 1)
            self.notes[key] = e
        return bar

    def _on_status_clicked(self, status: str) -> None:
        """Clicking the lit button again clears the status; otherwise only one button stays lit."""
        new = status if self.status_buttons[status].isChecked() else ""
        self._show_status(new)
        self.statusChanged.emit(new)

    def _show_status(self, status: str) -> None:
        for st, b in self.status_buttons.items():
            b.setChecked(st == status)

    def _select_tool(self, tool: Tool | None) -> None:
        for tid, b in self.tool_buttons.items():  # only one tool at a time
            if tool is not None and tid != tool.id and b.isChecked():
                b.blockSignals(True)
                b.setChecked(False)
                b.blockSignals(False)
        self.preview.set_tool(tool)
        self.sync_colour_bar()

    def selected_mark(self) -> tuple[int, Annotation] | None:
        t, marks = self.preview.tool, self.step.annotations if self.step else []
        if isinstance(t, SelectTool) and t.selected is not None and t.selected < len(marks):
            return (t.selected, marks[t.selected]) if isinstance(marks[t.selected], Annotation) else None
        return None

    def _restyle_selected(self, color: str | None = None, width: int | None = None, highlight=False) -> None:
        """Highlight swatches only restyle a Highlight, the other swatches never do."""
        sel = self.selected_mark()
        if sel and (color is None or isinstance(sel[1], Highlight) == highlight):
            self.annotationRestyled.emit(sel[0], color, width)

    def sync_colour_bar(self) -> None:
        sel = self.selected_mark()
        self.colour_bar.show_selection(sel[1] if sel else None)

    def eventFilter(self, obj, event):
        if obj is self.preview and event.type() in (QEvent.MouseButtonRelease, QEvent.KeyRelease):
            QTimer.singleShot(0, self.sync_colour_bar)  # after the preview has updated its selection
        return super().eventFilter(obj, event)

    def active_tool(self) -> Tool | None:
        return self.preview.tool

    def set_step(self, step: Step | None) -> None:
        if hasattr(self, "text_popup"):
            self._cancel_text()  # an unfinished label belongs to the old step
        self.step = step
        enabled = step is not None
        widgets = (
            self.caption,
            self.clear_btn,
            self.undo_btn,
            self.redo_btn,
            self.reset_crop_btn,
            *self.notes.values(),
            *self.status_buttons.values(),
        )
        for w in (*widgets, *self.tool_buttons.values(), *self.zoom_buttons.values()):
            w.setEnabled(enabled)
        self._show_status(step.extra.get("status", "") if step else "")
        for key, e in self.notes.items():
            e.setText(step.extra.get(key, "") if step else "")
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
        crop = next((op for op in self.step.operations if isinstance(op, Crop)), None)
        if crop is not None:  # show the crop as a dashed frame; the report gets only that area
            img = _with_crop_frame(img, crop)
        self.preview.set_pixmap(pil_to_pixmap(img))
        self.preview.set_marks(self.step.annotations)  # the Select tool hit-tests against these
        self.sync_colour_bar()
        self.reset_crop_btn.setEnabled(crop is not None)
        n = len(self.step.annotations)
        marks = f"   ·   {n} mark{'s' if n != 1 else ''}" if n else ""
        cropped = f"   ·   cropped to {crop.w} × {crop.h}" if crop else ""
        self.info.setText(
            f"{img.width} × {img.height} px{cropped}   ·   captured {self.step.captured_at}{marks}"
        )
        self.clear_btn.setEnabled(n > 0)

    def set_watermark(self, text: str | None) -> None:
        self.preview.set_watermark(text)
