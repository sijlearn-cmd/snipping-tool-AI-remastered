"""Middle panel: preview of the selected step and the editing tools (its details are in `StepDetails`).

Shows one Step (with its annotations drawn) and reports edits through signals;
the main window applies them to the Document.
"""

from __future__ import annotations

from pathlib import Path

from PIL import ImageDraw
from PySide6.QtCore import QEvent, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from snapdoc.colours import marker_width
from snapdoc.gui.colour_bar import ColourBar
from snapdoc.gui.first_run import FirstRunTips
from snapdoc.gui.markup_bar import MarkupBar, typing_in_text_field
from snapdoc.gui.preview import ZOOM_STEP, Preview
from snapdoc.gui.qt_utils import pil_to_pixmap
from snapdoc.gui.redaction_flow import RedactionFlow
from snapdoc.gui.step_details import StepDetails
from snapdoc.gui.theme import set_role
from snapdoc.gui.tools import SelectTool, Style, TextRequest, Tool, default_tools
from snapdoc.imaging.annotations import Annotation, Highlight, Marker, next_badge_number
from snapdoc.imaging.operations import Crop
from snapdoc.imaging.render import render_step
from snapdoc.model import Step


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
    annotationsAdded = Signal(list)  # several marks at once = one undo step (Find sensitive data)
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

        self.style_ = Style()  # shared by every tool; the colour bar changes it
        self.tools: list[Tool] = default_tools(self.style_, self._next_badge_number)
        self.colour_bar = ColourBar(self.style_)
        self.markup_bar = MarkupBar(self.tools, self.colour_bar, self)
        bar = self.markup_bar
        self.tool_buttons = bar.tool_buttons
        self.undo_btn, self.redo_btn, self.more_btn = bar.undo_btn, bar.redo_btn, bar.more_btn
        self.clear_btn, self.reset_crop_btn = bar.clear_action, bar.reset_crop_action
        bar.toolChanged.connect(self._select_tool)
        bar.undoRequested.connect(self.undoRequested)
        bar.redoRequested.connect(self.redoRequested)
        bar.clearRequested.connect(self.clearAnnotations)
        bar.resetCropRequested.connect(self.resetCrop)
        lay.addWidget(FirstRunTips())
        lay.addWidget(bar)
        cb = self.colour_bar
        cb.colourPicked.connect(lambda c: self._restyle_selected(color=c))
        cb.highlightPicked.connect(lambda c: self._restyle_selected(color=c, highlight=True))
        cb.widthPicked.connect(lambda w: self._restyle_selected(width=w))

        # "Step N of M", caption, result chips and notes live in the panel on the right (card 108);
        # the main window places `editor.details` beside the editor.
        self.details = StepDetails()
        self.header = self.details  # same small API the old strip had (set_status, heading_text...)
        self.details.captionEdited.connect(self.captionEdited)
        self.details.statusChanged.connect(self.statusChanged)
        self.details.noteEdited.connect(self.noteEdited)
        self.caption = self.details.caption
        self.status_buttons = self.details.chips
        self.notes = self.details.notes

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
        self.redaction_flow = RedactionFlow(self)
        self.redaction_flow.redactionsAccepted.connect(self.annotationsAdded)
        lay.addWidget(self.redaction_flow.bar)
        lay.addWidget(self.preview, 1)
        self.missing_label = QLabel("")  # takes the preview's place when the PNG is gone
        self.missing_label.setAlignment(Qt.AlignCenter)
        self.missing_label.setWordWrap(True)
        set_role(self.missing_label, "caption")
        lay.addWidget(self.missing_label, 1)
        self.info = QLabel("")
        set_role(self.info, "caption")
        lay.addLayout(self._zoom_bar())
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
        bar.addWidget(self.info, 1)  # image info on the left, zoom buttons on the right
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
            b.setFlat(True)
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

    def _select_tool(self, tool: Tool | None) -> None:
        self.preview.set_tool(tool)
        self.sync_colour_bar()

    def keyPressEvent(self, e):
        """Esc that the preview did not use (no mark to deselect) puts the active tool down."""
        if e.key() == Qt.Key_Escape and not typing_in_text_field() and self.markup_bar.put_tool_down():
            return
        super().keyPressEvent(e)

    def selected_mark(self) -> tuple[int, Annotation] | None:
        t, marks = self.preview.tool, self.step.annotations if self.step else []
        if isinstance(t, SelectTool) and t.selected is not None and t.selected < len(marks):
            return (t.selected, marks[t.selected]) if isinstance(marks[t.selected], Annotation) else None
        return None

    def _restyle_selected(self, color: str | None = None, width: int | None = None, highlight=False) -> None:
        """Highlight swatches only restyle a Highlight, the other swatches never do."""
        sel = self.selected_mark()
        if sel and (color is None or isinstance(sel[1], Highlight) == highlight):
            if width is not None and isinstance(sel[1], Marker):
                width = marker_width(width)  # menu widths are line widths; the pen scales them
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
            self.redaction_flow.drop()  # so do proposed redactions
        self.step = step
        self._show_missing(None)
        enabled = step is not None
        widgets = (
            self.clear_btn,
            self.undo_btn,
            self.redo_btn,
            self.more_btn,
            self.clear_btn,
            self.reset_crop_btn,
            *self.notes.values(),
        )
        for w in (*widgets, *self.tool_buttons.values(), *self.zoom_buttons.values()):
            w.setEnabled(enabled)
        self.header.set_editable(enabled)
        self.header.set_status(step.extra.get("status", "") if step else "")
        for key, e in self.notes.items():
            e.setText(step.extra.get(key, "") if step else "")
        if step is None:
            self.preview.set_pixmap(None)
            self.header.set_caption("")
            self.header.set_position(None, 0)
            self.info.setText("")
            return
        self.header.set_caption(step.caption)
        self.refresh()
        self.preview.fit()  # a new step always starts at Fit

    def _show_missing(self, name: str | None) -> None:
        """Say that screenshot file `name` is missing and switch the image tools off; None = all fine.

        Caption, result and notes stay editable: they live in `details`, not here.
        """
        found = name is None
        self.missing_label.setText(
            "" if found else f"The screenshot file is missing:\n{name}\n\nUse Replace to pick an image."
        )
        self.missing_label.setVisible(not found)
        self.preview.setVisible(found)
        # The whole row, so that a finished search can't switch its own button back on.
        self.markup_bar.setEnabled(found)

    def set_position(self, index: int | None, total: int) -> None:
        """Tell the heading which step this is ("Step 2 of 5"); index is 0-based."""
        self.header.set_position(index, total)

    def refresh(self) -> None:
        """Redraw the current step, including its annotations."""
        if self.step is None:
            return
        # Operations (e.g. resize) are left out here so mouse positions map 1:1 to screenshot pixels.
        try:
            img = render_step(self.step, apply_operations=False)
        except FileNotFoundError:  # deleted while SnapDoc is open
            self._show_missing(Path(self.step.image_path).name)
            self.preview.set_pixmap(None)
            self.preview.set_marks([])
            self.info.setText("")
            for b in self.zoom_buttons.values():
                b.setEnabled(False)
            return
        self._show_missing(None)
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
