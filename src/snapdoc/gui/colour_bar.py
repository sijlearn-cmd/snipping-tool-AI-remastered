"""Colour bar under the mark-up tools: colour swatches, highlight swatches, recent colours,
"More…" (full colour dialog) and the line width.

It edits one shared `Style` object that every tool reads when it makes a mark, so a click on a
swatch changes the colour of the *next* mark. Recent colours are kept in QSettings.
"""

from __future__ import annotations

from PySide6.QtCore import QSettings, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QColorDialog, QHBoxLayout, QLabel, QSpinBox, QToolButton, QWidget

from snapdoc import APP_NAME
from snapdoc.colours import HIGHLIGHT_PALETTE, PALETTE, RecentColours, normalise
from snapdoc.gui.tools import Style

RECENT_KEY = "marks/recent_colours"
SWATCH_CSS = (
    "QToolButton{background:%s;border:1px solid #888;border-radius:3px;min-width:16px;min-height:16px}"
    "QToolButton:checked{border:2px solid #222}"
)


def _swatch(color: str, tip: str) -> QToolButton:
    b = QToolButton()
    b.setCheckable(True)
    b.setAutoRaise(False)
    b.setFixedSize(20, 20)
    b.setToolTip(tip)
    b.setStyleSheet(SWATCH_CSS % color)
    return b


class ColourBar(QWidget):
    styleChanged = Signal()
    # Also fired on every pick, so a selected mark can be restyled (new marks use the shared Style).
    colourPicked = Signal(str)
    highlightPicked = Signal(str)
    widthPicked = Signal(int)

    def __init__(self, style: Style, qs: QSettings | None = None):
        super().__init__()
        self.style_ = style
        self.qs = qs or QSettings(APP_NAME, APP_NAME)
        self._shown: tuple[str, int | None, bool] | None = None  # selected mark: (colour, width, highlight?)
        saved = self.qs.value(RECENT_KEY, [])
        self.recent = RecentColours.from_list([saved] if isinstance(saved, str) else saved)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(3)
        lay.addWidget(QLabel("Colour:"))
        self.colour_buttons: dict[str, QToolButton] = {}
        for c in PALETTE:
            b = _swatch(c, f"Use {c} for boxes, ellipses, lines and arrows")
            b.clicked.connect(lambda _=False, c=c: self.set_colour(c))
            lay.addWidget(b)
            self.colour_buttons[c] = b
        self.more_btn = QToolButton()
        self.more_btn.setText("More…")
        self.more_btn.setToolTip("Pick any colour")
        self.more_btn.clicked.connect(self._pick_more)
        lay.addWidget(self.more_btn)

        lay.addSpacing(8)
        lay.addWidget(QLabel("Recent:"))
        # Fixed slots, re-coloured on every pick; empty slots are hidden.
        self.recent_buttons: list[QToolButton] = []
        for i in range(self.recent.max):
            b = _swatch("#ffffff", "")
            b.clicked.connect(lambda _=False, i=i: self.set_colour(self.recent.to_list()[i]))
            lay.addWidget(b)
            self.recent_buttons.append(b)

        lay.addSpacing(8)
        lay.addWidget(QLabel("Highlight:"))
        self.highlight_buttons: dict[str, QToolButton] = {}
        for c in HIGHLIGHT_PALETTE:
            b = _swatch(c, f"Use {c} for highlights")
            b.clicked.connect(lambda _=False, c=c: self.set_highlight_colour(c))
            lay.addWidget(b)
            self.highlight_buttons[c] = b

        lay.addSpacing(8)
        lay.addWidget(QLabel("Width:"))
        self.width_spin = QSpinBox()
        self.width_spin.setRange(1, 20)
        self.width_spin.setSuffix(" px")
        self.width_spin.setToolTip("Line width of new boxes, ellipses, lines and arrows")
        self.width_spin.setValue(max(1, min(20, style.width)))
        self.width_spin.valueChanged.connect(self.set_width)
        lay.addWidget(self.width_spin)
        lay.addStretch(1)
        self._refresh()

    # ---------- changes (each one click) ----------
    def set_colour(self, color: str) -> None:
        c = normalise(color)
        self.style_.color = c
        self.recent.use(c)
        self.qs.setValue(RECENT_KEY, self.recent.to_list())
        self._shown = None  # a pick always shows the picked colour
        self._refresh()
        self.styleChanged.emit()
        self.colourPicked.emit(c)

    def set_highlight_colour(self, color: str) -> None:
        self.style_.highlight_color = normalise(color)
        self._shown = None
        self._refresh()
        self.styleChanged.emit()
        self.highlightPicked.emit(self.style_.highlight_color)

    def set_width(self, width: int) -> None:
        self.style_.width = int(width)
        if self._shown is not None:
            self._shown = (self._shown[0], int(width), self._shown[2])
        self.styleChanged.emit()
        self.widthPicked.emit(int(width))

    def show_selection(self, mark: object | None) -> None:
        """Show a selected mark's colour and width, or (None) the style the next mark gets.

        Never changes the style itself. A mark without a width (e.g. a Highlight) greys out the spin box.
        """
        self._shown = None
        if mark is not None:
            self._shown = (
                getattr(mark, "color", "").lower(),
                getattr(mark, "width", None),
                hasattr(mark, "opacity"),
            )
        self._refresh()

    def _pick_more(self) -> None:
        picked = QColorDialog.getColor(QColor(self.style_.color), self, "Mark colour")
        if picked.isValid():
            self.set_colour(picked.name())

    # ---------- show the current choice ----------
    def _refresh(self) -> None:
        colour, hl = self.style_.color.lower(), self.style_.highlight_color.lower()
        width: int | None = self.style_.width
        if self._shown is not None:
            mark_colour, width, is_highlight = self._shown
            colour, hl = ("", mark_colour) if is_highlight else (mark_colour, "")
        self.width_spin.setEnabled(width is not None)
        if width is not None and self.width_spin.value() != width:
            self.width_spin.blockSignals(True)
            self.width_spin.setValue(max(1, min(20, width)))
            self.width_spin.blockSignals(False)
        for c, b in self.colour_buttons.items():
            b.setChecked(c == colour)
        for c, b in self.highlight_buttons.items():
            b.setChecked(c == hl)
        recent = self.recent.to_list()
        for i, b in enumerate(self.recent_buttons):
            b.setVisible(i < len(recent))
            if i < len(recent):
                b.setStyleSheet(SWATCH_CSS % recent[i])
                b.setToolTip(f"Recently used: {recent[i]}")
                b.setChecked(recent[i] == colour)
