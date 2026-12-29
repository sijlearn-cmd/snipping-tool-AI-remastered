"""The step details panel on the right (card 108).

One job: show and edit the open step's heading, caption, result (Pass / Fail / Blocked) and the
Expected / Actual notes, with the report's Test case ID, Tester and Environment below them.
It reports edits through signals; `StepEditor` forwards them and the main window applies them to
the Document. Only the width rules (`usable_width`) are plain functions, so they test without a window.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc.gui import icons, theme
from snapdoc.gui.report_header import ReportHeader
from snapdoc.gui.step_header import STATUS_CHIPS, CaptionEdit, StatusChip
from snapdoc.gui.theme import SPACING, set_role
from snapdoc.model import STEP_NOTE_KEYS

DEFAULT_WIDTH = 320  # our own choice: wide enough for a caption, narrow enough to leave the screenshot room
MIN_WIDTH = 260  # at a 1024 px window the panel may shrink to this; nothing is cut off
WIDTH_KEY = "layout/details_width"  # QSettings key, in px
MAX_SHARE = 0.5  # a saved width above half the window is treated as stale (e.g. from a bigger screen)
EMPTY_TEXT = "Capture a step to see its details"
SOURCE_TEXT = "Written from your click \u2014 {kind} \u201c{name}\u201d"
MIN_NOTE_LINES = 2  # our own choice: enough to show that the box takes more than one line
MAX_NOTE_LINES = 4  # then it scrolls; two full boxes still fit a 1366x768 screen


def usable_width(saved: object, window_width: int) -> int:
    """The saved panel width if it still makes sense for this window, else the default."""
    try:
        w = int(saved)  # type: ignore[call-overload]
    except (TypeError, ValueError):
        return DEFAULT_WIDTH
    return w if MIN_WIDTH <= w <= window_width * MAX_SHARE else DEFAULT_WIDTH


def _stack_report_fields(header: ReportHeader) -> None:
    """Re-lay the header's three fields as label-above-field rows: a 320 px column is too narrow
    for the one-row layout the old top strip used. The fields themselves are kept as they are."""
    fields = (header.f_case, header.f_tester, header.f_env)
    old = header.layout()
    if old is not None:
        scrap = QWidget()
        scrap.setLayout(old)  # hand the old row layout (and its labels) to a throw-away widget
        for f in fields:
            f.setParent(header)  # keep the fields: the scrap widget would delete them with it
        scrap.deleteLater()
    form = QFormLayout(header)
    form.setContentsMargins(0, 0, 0, 0)
    form.setVerticalSpacing(SPACING["xs"])
    form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
    for label, field in (
        ("Test case ID", header.f_case),
        ("Tester", header.f_tester),
        ("Environment", header.f_env),
    ):
        field.setMinimumWidth(0)
        field.setMaximumWidth(16777215)
        form.addRow(label, field)


class NoteEdit(CaptionEdit):
    """An Expected / Actual box: CaptionEdit's growing and Tab handling, but line breaks are kept."""

    def visible_lines(self) -> int:
        return max(MIN_NOTE_LINES, min(MAX_NOTE_LINES, self._content_lines()))

    def keyPressEvent(self, e) -> None:
        QPlainTextEdit.keyPressEvent(self, e)  # Enter starts a new line

    def insertFromMimeData(self, source) -> None:
        QPlainTextEdit.insertFromMimeData(self, source)  # pasted logs keep their lines


class StepDetails(QWidget):
    captionEdited = Signal(str)
    statusChanged = Signal(str)  # "pass" / "fail" / "blocked", or "" to clear
    noteEdited = Signal(str, str)  # note key ("expected" / "actual"), text
    editReportRequested = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumWidth(MIN_WIDTH)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(SPACING["m"], SPACING["m"], SPACING["m"], SPACING["m"])
        lay.setSpacing(SPACING["s"])

        self.heading = QLabel("")
        set_role(self.heading, "subtitle")
        lay.addWidget(self.heading)

        self.empty_label = QLabel(EMPTY_TEXT)
        self.empty_label.setWordWrap(True)
        set_role(self.empty_label, "caption")
        lay.addWidget(self.empty_label)

        # everything that belongs to one step sits in this block, hidden while no step is open
        self.step_block = QWidget()
        block = QVBoxLayout(self.step_block)
        block.setContentsMargins(0, 0, 0, 0)
        block.setSpacing(SPACING["s"])
        block.addWidget(self._section_label("Caption"))
        self.caption = CaptionEdit()
        self.caption.setPlaceholderText("Caption for this step, e.g. “Click Add to Cart”")
        self.caption.textEdited.connect(self.captionEdited)
        block.addWidget(self.caption)

        # "Written from your click": shown only while the caption is still the one SnapDoc wrote
        self.source_lookup: Callable[[], dict[str, str] | None] | None = None  # set by the main window
        self.source_box = QWidget()
        self.source_box.setObjectName("captionSource")
        src = QHBoxLayout(self.source_box)
        src.setContentsMargins(0, 0, 0, 0)
        src.setSpacing(SPACING["xs"])
        self.source_icon = QLabel()
        src.addWidget(self.source_icon, 0, Qt.AlignTop)
        self.source_label = QLabel("")
        self.source_label.setWordWrap(True)
        set_role(self.source_label, "caption")
        src.addWidget(self.source_label, 1)
        self.source_box.setVisible(False)
        block.addWidget(self.source_box)
        self.caption.textEdited.connect(lambda _t: self.source_box.setVisible(False))

        block.addWidget(self._section_label("Result"))
        chips = QWidget()
        chip_row = QHBoxLayout(chips)
        chip_row.setContentsMargins(0, 0, 0, 0)
        chip_row.setSpacing(SPACING["xs"])
        self.chips: dict[str, StatusChip] = {}
        for status, (_label, _tip, key, _token) in STATUS_CHIPS.items():
            chip = StatusChip(status)
            chip.clicked.connect(lambda _on, st=status: self._on_chip_clicked(st))
            chip_row.addWidget(chip)
            self.chips[status] = chip
            if key:
                QShortcut(QKeySequence(key), self, activated=chip.click)
        chip_row.addStretch(1)
        block.addWidget(chips)

        self.notes: dict[str, NoteEdit] = {}
        for key in STEP_NOTE_KEYS:
            block.addWidget(self._section_label(f"{key.capitalize()} result"))
            e = NoteEdit()
            e.setPlaceholderText(f"{key.capitalize()} result")
            e.textEdited.connect(lambda text, k=key: self.noteEdited.emit(k, text))
            block.addWidget(e)
            self.notes[key] = e
        lay.addWidget(self.step_block)
        lay.addStretch(1)

        # Report section: the header widget is added later by `set_report_header`
        self.report_box = QWidget()
        self._report_lay = QVBoxLayout(self.report_box)
        self._report_lay.setContentsMargins(0, 0, 0, 0)
        self._report_lay.setSpacing(SPACING["s"])
        self._report_lay.addWidget(self._section_label("Report"))
        self.edit_report_link = QPushButton("Edit report details…")
        self.edit_report_link.setFlat(True)
        self.edit_report_link.setCursor(Qt.PointingHandCursor)
        self.edit_report_link.setToolTip("Open the Export dialog to edit the report's title, layout and more")
        self.edit_report_link.clicked.connect(self.editReportRequested)
        self._report_lay.addWidget(self.edit_report_link, 0, Qt.AlignLeft)
        lay.addWidget(self.report_box)
        self.set_position(None, 0)

    @staticmethod
    def _section_label(text: str) -> QLabel:
        label = QLabel(text)
        set_role(label, "body_strong")
        return label

    def set_report_header(self, header: ReportHeader) -> None:
        """Host the report's Test case ID / Tester / Environment fields in the Report section."""
        _stack_report_fields(header)
        self._report_lay.insertWidget(1, header)

    # --- the same small API StepHeader had, so StepEditor and its callers keep working ---
    def set_position(self, index: int | None, total: int) -> None:
        """index is 0-based; None means no step is selected."""
        self.heading.setText("" if index is None else f"Step {index + 1} of {total}")
        self._sync_empty_state(index is not None)

    def heading_text(self) -> str:
        return self.heading.text()

    def set_status(self, status: str) -> None:
        for st, chip in self.chips.items():
            chip.setChecked(st == status)

    def set_caption(self, text: str) -> None:
        self.caption.setText(text)
        self.set_caption_source(self.source_lookup() if self.source_lookup else None)

    def set_caption_source(self, source: dict[str, str] | None) -> None:
        """Show "Written from your click — button “Add to Cart”", or hide the box when there is no source."""
        if not source or not source.get("name"):
            self.source_box.setVisible(False)
            return
        self.source_label.setText(SOURCE_TEXT.format(kind=source.get("kind", "control"), name=source["name"]))
        self.source_icon.setPixmap(icons.icon("select", theme.current_tokens()["muted"]).pixmap(16, 16))
        self.source_box.setVisible(True)

    def set_editable(self, enabled: bool) -> None:
        self.caption.setEnabled(enabled)
        for chip in self.chips.values():
            chip.setEnabled(enabled)
        for e in self.notes.values():
            e.setEnabled(enabled)
        self._sync_empty_state(enabled)

    def _sync_empty_state(self, has_step: bool) -> None:
        self.step_block.setVisible(has_step)
        self.heading.setVisible(has_step)
        self.empty_label.setVisible(not has_step)

    def _on_chip_clicked(self, status: str) -> None:
        """Clicking the lit chip again clears the status; otherwise only one chip stays lit."""
        new = status if self.chips[status].isChecked() else ""
        self.set_status(new)
        self.statusChanged.emit(new)
