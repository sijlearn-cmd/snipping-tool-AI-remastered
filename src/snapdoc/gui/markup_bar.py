"""The mark-up bar above the preview: icon tools, letter keys, colour bar, undo / redo and "more".

One row (docs/UI_SPEC.md section 7): Select | shapes | emphasis + labels | redact + find sensitive data, crop | colours ... undo redo more.
`TOOL_KEYS` is the one table the tooltip, the shortcut and the tests read.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLineEdit,
    QMenu,
    QPlainTextEdit,
    QTextEdit,
    QToolButton,
    QWidget,
)

from snapdoc.gui import icons, theme
from snapdoc.gui.tools import Tool

# tool id -> (key, icon name). Keys follow Greenshot / Figma where they agree (UI_SPEC section 7).
TOOL_KEYS: dict[str, tuple[str, str]] = {
    "select": ("V", "select"),
    "box": ("R", "box"),
    "ellipse": ("E", "ellipse"),
    "line": ("L", "line"),
    "arrow": ("A", "arrow"),
    "highlight": ("H", "highlight"),
    "badge": ("N", "badge"),
    "text": ("T", "text"),
    "redact": ("O", "redact"),
    "crop": ("C", "crop"),
}
# Left-to-right order; each inner tuple is one group, with a divider between groups.
TOOL_GROUPS = (
    ("select",),
    ("box", "ellipse", "line", "arrow"),
    ("highlight", "badge", "text"),
    ("redact", "crop"),
)
TOOL_ORDER = [t for group in TOOL_GROUPS for t in group]
BUTTON_SIZE = 32
FIND_KEYS = "Ctrl+Shift+D"
FIND_TIP = f"Find sensitive data ({FIND_KEYS}): look for emails, phone and card numbers, keys"
_TEXT_WIDGETS = (QLineEdit, QTextEdit, QPlainTextEdit)


def typing_in_text_field() -> bool:
    """True while the keyboard focus is in a field where letters are text, not shortcuts."""
    return isinstance(QApplication.focusWidget(), _TEXT_WIDGETS)


def _divider() -> QFrame:
    """A 1 px vertical line between tool groups; its colour is the theme's `divider` (QFrame[divider] rule)."""
    line = QFrame()
    line.setProperty("divider", "true")
    line.setFixedSize(1, BUTTON_SIZE - 8)
    return line


class MarkupBar(QWidget):
    toolChanged = Signal(object)  # the active Tool, or None when no tool is active
    undoRequested = Signal()
    redoRequested = Signal()
    clearRequested = Signal()
    resetCropRequested = Signal()
    findRequested = Signal()  # "Find sensitive data" on this step
    findAllRequested = Signal()  # ... on all steps

    def __init__(self, tools: list[Tool], colour_bar: QWidget, owner: QWidget):
        """`owner` is the editor panel: the letter keys work while focus is anywhere inside it."""
        super().__init__()
        by_id = {t.id: t for t in tools}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        self.tool_buttons: dict[str, QToolButton] = {}
        for n, group in enumerate(TOOL_GROUPS):
            if n:
                lay.addWidget(_divider())
            for tid in group:
                lay.addWidget(self._tool_button(by_id[tid], owner))
                if tid == "redact":  # the command sits right after Redact, in the same group
                    lay.addWidget(self._find_button(owner))
        lay.addWidget(_divider())
        lay.addWidget(colour_bar)
        self.colour_bar = colour_bar
        if hasattr(colour_bar, "set_tool"):
            colour_bar.set_tool(None)  # no tool active yet
        lay.addStretch(1)
        self.undo_btn = self._icon_button("undo", "Undo the last mark change (Ctrl+Z)")
        self.redo_btn = self._icon_button("redo", "Redo (Ctrl+Y or Ctrl+Shift+Z)")
        self.undo_btn.clicked.connect(self.undoRequested.emit)
        self.redo_btn.clicked.connect(self.redoRequested.emit)
        self.more_btn = self._icon_button("more", "More: clear marks, reset crop")
        self.more_btn.setPopupMode(QToolButton.InstantPopup)
        self.clear_action = QAction("Clear marks", self)
        self.clear_action.setToolTip("Remove all marks from this step")
        self.clear_action.triggered.connect(self.clearRequested.emit)
        self.reset_crop_action = QAction("Reset crop", self)
        self.reset_crop_action.setToolTip("Show the whole screenshot again in the report")
        self.reset_crop_action.triggered.connect(self.resetCropRequested.emit)
        menu = QMenu(self.more_btn)
        menu.addAction(self.clear_action)
        menu.addAction(self.reset_crop_action)
        self.more_btn.setMenu(menu)
        for b in (self.undo_btn, self.redo_btn, self.more_btn):
            lay.addWidget(b)
        for keys, sig in (
            ("Ctrl+Z", self.undoRequested),
            ("Ctrl+Y", self.redoRequested),
            ("Ctrl+Shift+Z", self.redoRequested),
        ):
            QShortcut(QKeySequence(keys), owner, activated=sig.emit)
        self._icon_colour = ""
        self.retint()

    # ---------- building ----------
    def _icon_button(self, icon_name: str, tip: str) -> QToolButton:
        b = QToolButton()
        b.setProperty("icon_name", icon_name)
        b.setToolTip(tip)
        b.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
        b.setFocusPolicy(Qt.TabFocus)
        b.setAutoRaise(True)
        return b

    def _find_button(self, owner: QWidget) -> QToolButton:
        """A command, not a tool: it never stays pressed. Click = this step; the small arrow = more choices."""
        b = self._icon_button("shield", FIND_TIP)
        b.setFixedSize(BUTTON_SIZE + 12, BUTTON_SIZE)  # room for the small arrow
        b.setPopupMode(QToolButton.MenuButtonPopup)
        menu = QMenu(b)
        menu.addAction("On this step").triggered.connect(self.findRequested.emit)
        menu.addAction("On all steps").triggered.connect(self.findAllRequested.emit)
        b.setMenu(menu)
        b.clicked.connect(self.findRequested.emit)
        self.find_btn = b
        # A modifier shortcut, so it also works while the caption box has focus (letter keys do not).
        QShortcut(
            QKeySequence(FIND_KEYS),
            owner,
            activated=self._find_key_pressed,
            context=Qt.WidgetWithChildrenShortcut,
        )
        return b

    def _find_key_pressed(self) -> None:
        if self.find_btn.isEnabled():  # not while a search runs or with no step
            self.findRequested.emit()

    def _tool_button(self, tool: Tool, owner: QWidget) -> QToolButton:
        key, icon_name = TOOL_KEYS[tool.id]
        hint = tool.tip[:1].lower() + tool.tip[1:]
        b = self._icon_button(icon_name, f"{tool.label} ({key}): {hint}")
        b.setCheckable(True)
        b.toggled.connect(lambda on, t=tool: self._on_toggled(t, on))
        self.tool_buttons[tool.id] = b
        QShortcut(
            QKeySequence(key),
            owner,
            activated=lambda t=tool: self._key_pressed(t),
            context=Qt.WidgetWithChildrenShortcut,
        )
        return b

    # ---------- behaviour ----------
    def _on_toggled(self, tool: Tool, on: bool) -> None:
        if on:
            for tid, b in self.tool_buttons.items():  # only one tool at a time
                if tid != tool.id and b.isChecked():
                    b.blockSignals(True)
                    b.setChecked(False)
                    b.blockSignals(False)
        if hasattr(self.colour_bar, "set_tool"):
            self.colour_bar.set_tool(tool.id if on else None)
        self.toolChanged.emit(tool if on else None)

    def _key_pressed(self, tool: Tool) -> None:
        """A letter key picks its tool; the same key again puts it down. Ignored while typing."""
        if typing_in_text_field():
            return
        b = self.tool_buttons[tool.id]
        b.setChecked(not b.isChecked())

    def put_tool_down(self) -> bool:
        """Deactivate the active tool (Esc). Returns True if there was one."""
        for b in self.tool_buttons.values():
            if b.isChecked():
                b.setChecked(False)
                return True
        return False

    # ---------- icons follow the theme ----------
    def retint(self) -> None:
        colour = theme.current_tokens()["text"]
        if colour == self._icon_colour:
            return
        self._icon_colour = colour
        for b in (*self.tool_buttons.values(), self.find_btn, self.undo_btn, self.redo_btn, self.more_btn):
            b.setIcon(icons.icon(b.property("icon_name"), colour))
        self.clear_action.setIcon(icons.icon("clear-marks", colour))
        self.reset_crop_action.setIcon(icons.icon("reset-crop", colour))

    def changeEvent(self, e):
        if e.type() in (QEvent.StyleChange, QEvent.PaletteChange) and hasattr(self, "more_btn"):
            self.retint()
        super().changeEvent(e)
