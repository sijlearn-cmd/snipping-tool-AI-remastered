"""Colour chip and width button at the end of the mark-up tools.

The chip opens a pop-over (`colour_popover.py`) with the palette of the active tool; the width button
is a menu of line thicknesses. Both edit one shared `Style` that every tool reads when it makes a mark,
so a pick changes the colour of the *next* mark (or restyles the selected one, via the `*Picked`
signals). Recent colours are kept in QSettings.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSettings, QSize, Qt, Signal
from PySide6.QtGui import QAction, QActionGroup, QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QColorDialog, QHBoxLayout, QInputDialog, QMenu, QSpinBox, QToolButton, QWidget

from snapdoc import APP_NAME
from snapdoc.colours import (
    HIGHLIGHT_PALETTE,
    PALETTE,
    WIDTH_PRESETS,
    RecentColours,
    colour_name,
    marker_width,
    normalise,
    palette_for,
    uses_width,
)
from snapdoc.gui import theme
from snapdoc.gui.colour_popover import ColourPopover
from snapdoc.gui.tools import Style
from snapdoc.imaging.annotations import Marker

RECENT_KEY = "marks/recent_colours"
BUTTON = 32  # px, same as the tool buttons


def _line_icon(width: int, colour: str) -> QIcon:
    """A short horizontal line drawn `width` px thick."""
    pm = QPixmap(QSize(28, 20))
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setPen(QPen(QColor(colour), width, Qt.SolidLine, Qt.FlatCap))
    p.drawLine(3, 10, 25, 10)
    p.end()
    return QIcon(pm)


class ColourChip(QToolButton):
    """A 20 px circle in the current colour with a small down arrow, inside a 32 px button."""

    def __init__(self) -> None:
        super().__init__()
        self.colour = ""
        self.setFixedSize(BUTTON + 8, BUTTON)
        self.setAutoRaise(True)
        self.setAccessibleName("Colour")

    def show_colour(self, colour: str) -> None:
        self.colour = colour
        self.setToolTip(f"Colour: {colour_name(colour)}")
        self.update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        t = theme.current_tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(t["border_strong"]), 1))
        p.setBrush(QColor(self.colour))
        p.drawEllipse(QRectF(5, (BUTTON - 20) / 2, 20, 20))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(t["text"]))
        x, y = BUTTON - 1.0, BUTTON / 2
        p.drawPolygon(QPolygonF([QPointF(x, y - 2), QPointF(x + 7, y - 2), QPointF(x + 3.5, y + 2)]))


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
        self._tool: str | None = "box"
        self._sel: tuple[bool, bool, bool] | None = None  # selected mark has (colour, width, is a highlight)
        self._shown: tuple[str, int | None, bool] | None = None  # selected mark: (colour, width, highlight?)
        saved = self.qs.value(RECENT_KEY, [])
        self.recent = RecentColours.from_list([saved] if isinstance(saved, str) else saved)

        self.popover = ColourPopover(self, PALETTE, HIGHLIGHT_PALETTE, self.recent.max)
        self.colour_buttons = self.popover.line_buttons
        self.highlight_buttons = self.popover.highlight_buttons
        self.recent_buttons = self.popover.recent_buttons
        self.more_btn = self.popover.custom_btn
        for c, b in self.colour_buttons.items():
            b.clicked.connect(lambda _=False, c=c: self._pick(c))
        for c, b in self.highlight_buttons.items():
            b.clicked.connect(lambda _=False, c=c: self._pick_highlight(c))
        for i, b in enumerate(self.recent_buttons):
            b.clicked.connect(lambda _=False, i=i: self._pick(self.recent.to_list()[i]))
        self.more_btn.clicked.connect(self._pick_more)
        self.popover.hexEntered.connect(self._hex_entered)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        self.chip = ColourChip()
        self.chip.clicked.connect(self._open_popover)
        lay.addWidget(self.chip)

        self.width_spin = QSpinBox(self)  # holds the width value; the width button is what people see
        self.width_spin.setRange(1, 20)
        self.width_spin.setValue(max(1, min(20, style.width)))
        self.width_spin.valueChanged.connect(self.set_width)
        self.width_spin.hide()
        self.width_btn = QToolButton()
        self.width_btn.setFixedSize(BUTTON + 8, BUTTON)
        self.width_btn.setAutoRaise(True)
        self.width_btn.setPopupMode(QToolButton.InstantPopup)
        self.width_btn.setAccessibleName("Line width")
        self.width_group = QActionGroup(self)
        menu = QMenu(self.width_btn)
        for label, px in WIDTH_PRESETS:
            a = QAction(f"{label} {px} px", menu)
            a.setData(px)
            a.triggered.connect(lambda _=False, px=px: self.set_width(px))
            menu.addAction(a)
        self.custom_width = QAction("Custom…", menu)
        self.custom_width.triggered.connect(self._pick_custom_width)
        menu.addAction(self.custom_width)
        for a in menu.actions():
            a.setCheckable(True)
            self.width_group.addAction(a)
        self.width_btn.setMenu(menu)
        lay.addWidget(self.width_btn)
        self._refresh()

    # ---------- which controls the tool uses ----------
    def set_tool(self, tool_id: str | None) -> None:
        """The active tool decides which controls show (None = no tool active)."""
        self._tool = tool_id
        self._refresh()

    def _state(self) -> tuple[bool, bool, bool]:
        """(chip shown, width shown, highlight palette?) for the tool, or for the selected mark."""
        if self._tool in (None, "select"):
            return self._sel if self._sel is not None else (False, False, False)
        return bool(palette_for(self._tool)), uses_width(self._tool), self._tool == "highlight"

    # ---------- changes ----------
    def _open_popover(self) -> None:
        self._refresh()
        self.popover.popup_below(self.chip)

    def _pick(self, colour: str) -> None:
        self.popover.close()
        if self._state()[2]:
            self.set_highlight_colour(colour)
        else:
            self.set_colour(colour)

    def _pick_highlight(self, colour: str) -> None:
        self.popover.close()
        self.set_highlight_colour(colour)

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
        self._refresh()
        self.styleChanged.emit()
        self.widthPicked.emit(int(width))

    def show_selection(self, mark: object | None) -> None:
        """Show a selected mark's colour and width, or (None) the style the next mark gets.

        Never changes the style itself. A mark without a width (e.g. a Highlight) hides the width button.
        """
        self._shown = self._sel = None
        if mark is not None:
            self._shown = (
                getattr(mark, "color", "").lower(),
                self._menu_width(mark),
                hasattr(mark, "opacity"),
            )
            self._sel = (bool(self._shown[0]), self._shown[1] is not None, self._shown[2])
        self._refresh()

    @staticmethod
    def _menu_width(mark: object) -> int | None:
        """The width-menu value for a mark. A Marker stores pen pixels, so map them back to the preset
        that draws them; 0 means no preset does (nothing is checked)."""
        width = getattr(mark, "width", None)
        if width is None or not isinstance(mark, Marker):
            return width
        return next((px for _, px in WIDTH_PRESETS if marker_width(px) == width), 0)

    def _pick_more(self) -> None:
        current = self.style_.highlight_color if self._state()[2] else self.style_.color
        self.popover.close()
        picked = QColorDialog.getColor(QColor(current), self, "Mark colour")
        if picked.isValid():
            self._pick(picked.name())

    def _hex_entered(self, text: str) -> None:
        try:
            colour = normalise(text)
        except ValueError:
            self.popover.show_hex_error(True)
            return
        self._pick(colour)

    def _pick_custom_width(self) -> None:
        value, ok = QInputDialog.getInt(self, "Line width", "Width (px):", self.style_.width, 1, 20)
        if ok:
            self.set_width(value)

    # ---------- show the current choice ----------
    def _refresh(self) -> None:
        chip, width_on, highlight = self._state()
        colour, hl = self.style_.color.lower(), self.style_.highlight_color.lower()
        width: int | None = self.style_.width
        if self._shown is not None:
            mark_colour, width, is_highlight = self._shown
            colour, hl = ("", mark_colour) if is_highlight else (mark_colour, "")
        self.chip.setVisible(chip)
        self.chip.show_colour(
            (hl or self.style_.highlight_color) if highlight else (colour or self.style_.color)
        )
        self.width_btn.setVisible(width_on)
        self.width_spin.setEnabled(width is not None)
        if width is not None and self.width_spin.value() != width:
            self.width_spin.blockSignals(True)
            self.width_spin.setValue(max(1, min(20, width)))
            self.width_spin.blockSignals(False)
        self._refresh_width_menu(width if width is not None else self.style_.width)
        for c, b in self.colour_buttons.items():
            b.setChecked(c == colour)
        for c, b in self.highlight_buttons.items():
            b.setChecked(c == hl)
        recent = self.recent.to_list()
        for i, b in enumerate(self.recent_buttons):
            if i < len(recent):
                b.set_colour(recent[i], colour_name(recent[i]))
                b.setChecked(recent[i] == colour)
        self.popover.show_palette(highlight, len(recent))

    def _refresh_width_menu(self, width: int) -> None:
        ink = theme.current_tokens()["text"]
        presets = [px for _, px in WIDTH_PRESETS]
        for a in self.width_btn.menu().actions():
            if a is self.custom_width:
                a.setChecked(width != 0 and width not in presets)
                a.setText("Custom…" if width in presets or not width else f"Custom… ({width} px)")
            else:
                a.setIcon(_line_icon(a.data(), ink))
                a.setChecked(a.data() == width)
        self.width_btn.setIcon(_line_icon(max(1, min(width, 10)), ink))
        self.width_btn.setToolTip(f"Line width: {width} px" if width else "Line width: custom")

    def changeEvent(self, e) -> None:
        if e.type() in (e.Type.StyleChange, e.Type.PaletteChange) and hasattr(self, "width_btn"):
            self._refresh()
        super().changeEvent(e)
