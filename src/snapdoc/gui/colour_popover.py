"""The colour pop-over: the active tool's palette, recent colours, "Custom colour…" and a hex field.

`ColourPopover` only lays out and shows buttons; `ColourBar` decides what a click means.
Swatches are drawn by hand so the selected ring (2 px `text`, 2 px `panel` gap) shows on every colour in both themes.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QRegion
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc.colours import PALETTE, colour_name
from snapdoc.gui import theme

SWATCH = 24  # px, WCAG 2.5.8 minimum target size
GAP = 8
PER_ROW = 5


class Swatch(QToolButton):
    """A 24 px round colour button; checked = ringed."""

    def __init__(self, colour: str = "", name: str = ""):
        super().__init__()
        self.setCheckable(True)
        self.setFixedSize(SWATCH, SWATCH)
        self.setCursor(Qt.PointingHandCursor)
        self.colour = ""
        self.set_colour(colour or PALETTE[0], name)

    def set_colour(self, colour: str, name: str = "") -> None:
        self.colour = colour
        label = name or colour_name(colour)
        self.setToolTip(label)
        self.setAccessibleName(label)
        self.update()

    def paintEvent(self, _event) -> None:
        t = theme.current_tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        centre = SWATCH / 2
        if self.isChecked():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t["text"]))
            p.drawEllipse(QRectF(0, 0, SWATCH, SWATCH))  # ring: 12 px radius ...
            p.setBrush(QColor(t["panel"]))
            p.drawEllipse(QRectF(2, 2, SWATCH - 4, SWATCH - 4))  # ... 2 px thick, then the 2 px gap
            fill = 7.0
        else:
            fill = 9.0
        p.setPen(QPen(QColor(t["border_strong"]), 1))
        p.setBrush(QColor(self.colour))
        p.drawEllipse(QRectF(centre - fill, centre - fill, 2 * fill, 2 * fill))
        if self.hasFocus():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(t["focus"]), 1, Qt.DashLine))
            p.drawEllipse(QRectF(0.5, 0.5, SWATCH - 1, SWATCH - 1))


class ColourPopover(QFrame):
    hexEntered = Signal(str)

    def __init__(
        self,
        parent: QWidget,
        line_colours: tuple[str, ...],
        highlight_colours: tuple[str, ...],
        recent_max: int,
    ):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setObjectName("ColourPopover")
        self.line_buttons = {c: Swatch(c) for c in line_colours}
        self.highlight_buttons = {c: Swatch(c) for c in highlight_colours}
        self.recent_buttons = [Swatch() for _ in range(recent_max)]
        self._palette: list[Swatch] = []
        self._hex_consumed = False

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(GAP)
        root.addWidget(QLabel("Colour"))
        self.grid = QGridLayout()
        self.grid.setSpacing(GAP)
        root.addLayout(self.grid)
        self.recent_caption = QLabel("Recent")
        root.addWidget(self.recent_caption)
        self.recent_row = QHBoxLayout()
        self.recent_row.setSpacing(GAP)
        for b in self.recent_buttons:
            self.recent_row.addWidget(b)
        self.recent_row.addStretch(1)
        root.addLayout(self.recent_row)
        bottom = QHBoxLayout()
        self.custom_btn = QToolButton()
        self.custom_btn.setText("Custom colour…")
        self.custom_btn.setToolTip("Pick any colour (the dialog has Pick Screen Color)")
        self.hex_edit = QLineEdit()
        self.hex_edit.setPlaceholderText("#rrggbb")
        self.hex_edit.setMaxLength(9)
        self.hex_edit.setFixedWidth(80)
        self.hex_edit.setAccessibleName("Hex colour")
        self.hex_edit.returnPressed.connect(self._hex_return)
        self.hex_edit.textEdited.connect(lambda _t: self.show_hex_error(False))
        bottom.addWidget(self.custom_btn)
        bottom.addStretch(1)
        bottom.addWidget(self.hex_edit)
        root.addLayout(bottom)
        self.apply_theme()

    def _hex_return(self) -> None:
        self._hex_consumed = True  # the same Enter must not also pick the focused swatch
        self.hexEntered.emit(self.hex_edit.text())

    # ---------- content ----------
    def show_palette(self, highlight: bool, recent_count: int) -> None:
        """Show the line or highlight palette (5 per row) and the first `recent_count` recent swatches."""
        for b in (*self.line_buttons.values(), *self.highlight_buttons.values()):
            self.grid.removeWidget(b)
            b.hide()
        self._palette = list((self.highlight_buttons if highlight else self.line_buttons).values())
        for i, b in enumerate(self._palette):
            self.grid.addWidget(b, i // PER_ROW, i % PER_ROW)
            b.show()
        n = 0 if highlight else recent_count  # recent colours are line colours
        self.recent_caption.setVisible(n > 0)
        for i, b in enumerate(self.recent_buttons):
            b.setVisible(i < n)
        self.adjustSize()

    def show_hex_error(self, on: bool) -> None:
        danger = theme.current_tokens()["danger"]
        self.hex_edit.setStyleSheet(f"QLineEdit{{border:1px solid {danger}}}" if on else "")

    def apply_theme(self) -> None:
        t = theme.current_tokens()
        r = theme.RADIUS["overlay"]
        self.setStyleSheet(
            f"#ColourPopover{{background:{t['panel']};border:1px solid {t['border']};border-radius:{r}px}}"
            f"QLabel{{color:{t['muted']};background:transparent}}"
            f"QLineEdit{{background:{t['panel']};color:{t['text']};border:1px solid {t['border']};"
            f"border-radius:{theme.RADIUS['control']}px;padding:2px 4px}}"
            f"QToolButton{{color:{t['text']};background:transparent;border:none;padding:4px}}"
            f"QToolButton:hover{{background:{t['hover']}}}"
        )

    def resizeEvent(self, event) -> None:
        # Round the corners with a mask instead of a translucent window: every pixel that is
        # shown stays an opaque `panel` colour (a translucent popup painted nothing on some systems).
        path = QPainterPath()
        r = theme.RADIUS["overlay"]
        path.addRoundedRect(QRectF(self.rect()), r, r)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))
        super().resizeEvent(event)

    def popup_below(self, anchor: QWidget) -> None:
        self.apply_theme()
        self.hex_edit.clear()
        self.show_hex_error(False)
        self.adjustSize()
        self.move(anchor.mapToGlobal(QPoint(0, anchor.height() + 2)))
        self.show()
        for b in self._palette:  # land on the selected swatch, else the first
            if b.isChecked():
                b.setFocus()
                return
        if self._palette:
            self._palette[0].setFocus()

    # ---------- keyboard ----------
    def _focus_order(self) -> list[Swatch]:
        return [*self._palette, *(b for b in self.recent_buttons if not b.isHidden())]

    def keyPressEvent(self, e) -> None:
        key = e.key()
        if self._hex_consumed:
            self._hex_consumed = False
            return
        if key == Qt.Key_Escape:
            self.close()
            return
        focused = self.focusWidget()
        if isinstance(focused, QToolButton) and key in (Qt.Key_Return, Qt.Key_Enter):
            focused.click()
            return
        order = self._focus_order()
        step = {Qt.Key_Left: -1, Qt.Key_Right: 1, Qt.Key_Up: -PER_ROW, Qt.Key_Down: PER_ROW}.get(key)
        if step is not None and focused in order:
            i = order.index(focused) + step  # type: ignore[arg-type]
            if 0 <= i < len(order):
                order[i].setFocus()
            return
        super().keyPressEvent(e)
