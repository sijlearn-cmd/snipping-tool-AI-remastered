"""The step card header: "Step N of M", a caption box that grows, and the Pass / Fail / Blocked chips.

One job: show and edit a step's heading, caption and result. It reports edits through signals;
`StepEditor` forwards them and the main window applies them to the Document.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from snapdoc.gui.theme import current_tokens, set_role

MAX_CAPTION_LINES = 3

# status -> (label, tooltip, shortcut or "", theme token used for the lit chip)
STATUS_CHIPS = {
    "pass": ("✓ Pass", "This step passed (Ctrl+Shift+P)", "Ctrl+Shift+P", "success"),
    "fail": ("✕ Fail", "This step failed (Ctrl+Shift+F)", "Ctrl+Shift+F", "danger"),
    "blocked": ("– Blocked", "Could not be tested", "", "warning"),
}


class CaptionEdit(QPlainTextEdit):
    """A caption box: one line high for short text, up to 3 lines for long text, then it scrolls.

    Enter finishes editing (no new line is ever inserted), so captions stay single-line in exports.
    """

    textEdited = Signal(str)  # the tester typed (not set from code)
    editingFinished = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setTabChangesFocus(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setLineWrapMode(QPlainTextEdit.WidgetWidth)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._silent = False
        self.textChanged.connect(self._on_changed)
        self.document().documentLayout().documentSizeChanged.connect(lambda _s: self._fit_height())
        self._fit_height()

    def text(self) -> str:
        return self.toPlainText()

    def setText(self, text: str) -> None:
        self._silent = True
        try:
            self.setPlainText(text)
        finally:
            self._silent = False
        self._fit_height()

    def clear(self) -> None:
        self.setText("")

    def visible_lines(self) -> int:
        """How many lines the box is showing right now (1 to MAX_CAPTION_LINES)."""
        return max(1, min(MAX_CAPTION_LINES, self._content_lines()))

    def _content_lines(self) -> int:
        block = self.document().firstBlock()
        lines = 0
        while block.isValid():
            lay = block.layout()
            lines += max(1, lay.lineCount() if lay else 1)
            block = block.next()
        return lines

    def _fit_height(self) -> None:
        line_h = self.fontMetrics().lineSpacing()
        margin = int(self.document().documentMargin() * 2) + 2 * self.frameWidth()
        self.setFixedHeight(line_h * self.visible_lines() + margin + 4)

    def _on_changed(self) -> None:
        self._fit_height()
        if not self._silent:
            self.textEdited.emit(self.toPlainText())

    def keyPressEvent(self, e) -> None:
        if e.key() in (Qt.Key_Return, Qt.Key_Enter) and not e.modifiers() & Qt.ShiftModifier:
            self.editingFinished.emit(self.toPlainText())
            self.clearFocus()
            return
        super().keyPressEvent(e)

    def insertFromMimeData(self, source) -> None:
        """Pasted text loses its line breaks so a caption stays one paragraph."""
        if source.hasText():
            self.insertPlainText(" ".join(source.text().split()))

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        self._fit_height()


class StatusChip(QPushButton):
    """A Pass / Fail / Blocked chip. When lit it is filled with its theme colour (read live, so a
    theme switch repaints it)."""

    def __init__(self, status: str) -> None:
        label, tip, _key, token = STATUS_CHIPS[status]
        super().__init__(label)
        self.status, self.token = status, token
        self.setCheckable(True)
        self.setProperty("status", status)
        self.setToolTip(tip)
        self.setCursor(Qt.PointingHandCursor)

    def sizeHint(self) -> QSize:
        s = super().sizeHint()
        return QSize(s.width() + 8, max(s.height(), 26))

    def paintEvent(self, _event) -> None:
        tokens = current_tokens()
        colour = QColor(tokens[self.token])
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(1, 1, -1, -1)
        radius = r.height() / 2
        if self.isChecked():
            p.setBrush(colour)
            p.setPen(Qt.NoPen)
            text_colour = QColor(tokens["on_accent"])
        else:
            hover = self.underMouse() and self.isEnabled()
            p.setBrush(QColor(tokens["hover"]) if hover else Qt.NoBrush)
            p.setPen(QPen(QColor(tokens["border"]), 1))
            text_colour = QColor(tokens["text"] if self.isEnabled() else tokens["text_disabled"])
        p.drawRoundedRect(r, radius, radius)
        p.setPen(text_colour)
        p.drawText(self.rect(), Qt.AlignCenter, self.text())
        if self.hasFocus():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(tokens["focus"]), 2))
            p.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), radius, radius)

    def lit_colour(self) -> str:
        """The hex colour this chip is filled with when lit (a theme token)."""
        return current_tokens()[self.token]


class StepHeader(QWidget):
    captionEdited = Signal(str)
    statusChanged = Signal(str)  # "pass" / "fail" / "blocked", or "" to clear

    def __init__(self) -> None:
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        top = QHBoxLayout()
        self.heading = QLabel("")
        set_role(self.heading, "subtitle")
        top.addWidget(self.heading, 1)
        self.chips: dict[str, StatusChip] = {}
        for status, (_label, _tip, key, _token) in STATUS_CHIPS.items():
            chip = StatusChip(status)
            chip.clicked.connect(lambda _on, st=status: self._on_chip_clicked(st))
            top.addWidget(chip)
            self.chips[status] = chip
            if key:
                QShortcut(QKeySequence(key), self, activated=chip.click)
        lay.addLayout(top)

        self.caption = CaptionEdit()
        self.caption.setPlaceholderText("Caption for this step, e.g. “Click Add to Cart”")
        self.caption.textEdited.connect(self.captionEdited)
        lay.addWidget(self.caption)

    def set_position(self, index: int | None, total: int) -> None:
        """index is 0-based; None means no step is selected."""
        self.heading.setText("" if index is None else f"Step {index + 1} of {total}")

    def heading_text(self) -> str:
        return self.heading.text()

    def set_status(self, status: str) -> None:
        for st, chip in self.chips.items():
            chip.setChecked(st == status)

    def set_caption(self, text: str) -> None:
        self.caption.setText(text)

    def set_editable(self, enabled: bool) -> None:
        self.caption.setEnabled(enabled)
        for chip in self.chips.values():
            chip.setEnabled(enabled)

    def _on_chip_clicked(self, status: str) -> None:
        """Clicking the lit chip again clears the status; otherwise only one chip stays lit."""
        new = status if self.chips[status].isChecked() else ""
        self.set_status(new)
        self.statusChanged.emit(new)
