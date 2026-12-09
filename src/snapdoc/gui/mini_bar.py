"""Mini mode: a slim, always-on-top capture bar that stands in for the main window (card 88).

Region · Window · Full · Record · "Steps 12" · Export · ⤢ (back to the full window).
The buttons call the same handlers as the main toolbar. The bar is its own top-level window
(no parent), so hiding the main window does not hide it. Colours come from theme tokens.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QPoint, QRect, QSettings, QSize, Qt, QTimer
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QToolButton, QWidget

from snapdoc.gui import icons, theme

POS_KEY = "ui/mini_pos"  # QSettings: "x,y" of the bar's top-left corner
MARGIN = 8  # how much of the bar must stay on a screen

# (action id, label, tooltip, icon). The ids match MainWindow._handlers().
BUTTONS = [
    ("capture_region", "Region", "Region: capture part of the screen (F10)", "capture-region"),
    ("capture_window", "Window", "Window: capture the front window (F11, Windows)", "capture-window"),
    ("capture_full", "Full", "Full screen: capture the whole screen (F9)", "capture-full"),
]


def clamp_to_screens(pos: QPoint | None, size: tuple[int, int], screens: list[QRect]) -> QPoint:
    """`pos` if the bar would still be on a screen there; otherwise top-centre of the first screen."""
    if pos is not None:
        rect = QRect(pos, QSize(*size))
        if any(s.intersects(rect.adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN)) for s in screens):
            return pos
    first = screens[0]
    return QPoint(first.left() + (first.width() - size[0]) // 2, first.top())


def _read_pos(qs: QSettings) -> QPoint | None:
    try:
        x, y = str(qs.value(POS_KEY, "")).split(",")
        return QPoint(int(x), int(y))
    except ValueError:
        return None


class _Grip(QLabel):
    """The drag handle: moves the whole bar while the mouse is held down."""

    def __init__(self, bar: MiniBar):
        super().__init__("⋮⋮")
        self._bar = bar
        self._offset: QPoint | None = None
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        self.setToolTip("Drag to move the bar")

    def mousePressEvent(self, e: QMouseEvent) -> None:
        self._offset = e.globalPosition().toPoint() - self._bar.pos()

    def mouseMoveEvent(self, e: QMouseEvent) -> None:
        if self._offset is not None:
            self._bar.move(e.globalPosition().toPoint() - self._offset)

    def mouseReleaseEvent(self, _e: QMouseEvent) -> None:
        self._offset = None
        self._bar.save_position()


class MiniBar(QWidget):
    def __init__(
        self,
        window: QMainWindow,
        handlers: dict[str, Callable],
        record_action,
        qs: QSettings,
    ):
        flags = Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
        super().__init__(None, flags)
        self.setObjectName("mini_bar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.main = window
        self.qs = qs
        self.active = False
        self.buttons: dict[str, QToolButton] = {}
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 4, 8, 4)
        row.setSpacing(4)
        self.grip = _Grip(self)
        row.addWidget(self.grip)
        for key, text, tip, icon in BUTTONS:
            row.addWidget(self._button(key, text, tip, icon, handlers[key]))
        rec = self._button(
            "record", "Record", "Record: capture every click as a step (F8 to start or stop)", "record"
        )
        rec.setCheckable(True)
        rec.clicked.connect(record_action.setChecked)  # same path as the toolbar button
        record_action.toggled.connect(self._on_record)
        row.addWidget(rec)
        self.steps_label = QLabel("Steps 0")
        self.steps_label.setToolTip("How many steps this session has")
        row.addWidget(self.steps_label)
        row.addWidget(
            self._button(
                "export", "Export", "Export: save a report in your last format", "export", handlers["export"]
            )
        )
        self.restore_button = self._button("restore", "⤢", "Full window: bring SnapDoc back", "", self.leave)
        row.addWidget(self.restore_button)
        self.retint()

    def _button(
        self, key: str, text: str, tip: str, icon: str, handler: Callable | None = None
    ) -> QToolButton:
        b = QToolButton()
        b.setText(text)
        b.setToolTip(tip)
        b.setAutoRaise(True)
        b.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        b.setProperty("icon_name", icon)
        if icon:
            b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        if handler is not None:
            b.clicked.connect(lambda _checked=False: handler())
        self.buttons[key] = b
        return b

    # ---------- look ----------
    def retint(self) -> None:
        """Apply the current theme tokens (called again when the theme changes)."""
        t = theme.current_tokens()
        for b in self.buttons.values():
            name = b.property("icon_name")
            if name:
                b.setIcon(icons.icon(name, t["text"]))
        self.grip.setStyleSheet(f"color: {t['muted']};")
        self.setStyleSheet(
            f"QWidget#mini_bar {{ background: {t['panel']}; border: 1px solid {t['border']};"
            f" border-radius: {theme.RADIUS['overlay']}px; }}"
            f" QLabel {{ color: {t['text']}; background: transparent; }}"
            f" QToolButton {{ color: {t['text']}; border: 1px solid transparent; padding: 3px 6px; }}"
            f" QToolButton:hover {{ background: {t['hover']}; }}"
            f" QToolButton:checked {{ background: {t['danger_subtle']}; color: {t['danger']};"
            f" border: 1px solid {t['danger']}; }}"
        )

    def _on_record(self, on: bool) -> None:
        rec = self.buttons["record"]
        rec.setChecked(on)
        rec.setText("Recording" if on else "Record")

    def set_steps(self, n: int) -> None:
        self.steps_label.setText(f"Steps {n}")

    # ---------- show / hide ----------
    def screens(self) -> list[QRect]:
        primary = QApplication.primaryScreen()
        ordered = [primary, *[s for s in QApplication.screens() if s is not primary]]
        return [s.availableGeometry() for s in ordered]

    def place(self) -> None:
        self.adjustSize()
        size = (self.width(), self.height())
        self.move(clamp_to_screens(_read_pos(self.qs), size, self.screens()))

    def save_position(self) -> None:
        self.qs.setValue(POS_KEY, f"{self.x()},{self.y()}")

    def enter(self) -> None:
        self.active = True
        self.place()
        self.reassert()

    def reassert(self) -> None:
        """Bar visible, main window hidden (also after a capture put the main window back)."""
        if not self.active:
            return
        self.main.hide()
        self.show()
        self.raise_()

    def hide_for_capture(self) -> None:
        self.hide()

    def leave(self) -> None:
        self.active = False
        self.hide()
        self.main.show()
        self.main.raise_()
        self.main.activateWindow()

    def schedule_reassert(self) -> None:
        QTimer.singleShot(0, self.reassert)
