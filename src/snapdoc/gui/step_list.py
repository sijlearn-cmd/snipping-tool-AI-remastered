"""Left panel: the list of steps with thumbnails. Drag to reorder, Delete to remove.

It shows a list of Steps and reports what the user did (signals); it never
changes the Document itself.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc.gui import icons, theme
from snapdoc.model import Step

THUMB = QSize(160, 96)
THUMB_ROLE = Qt.UserRole + 1  # the plain thumbnail, so the status dot can be redrawn
STATUS_TOKENS = {"pass": "success", "fail": "danger", "blocked": "warning"}  # status -> theme token
BUTTON_SIZE = 28
# (key, icon, tooltip) of the header buttons, left to right; "more" is added after them
HEADER_BUTTONS = (
    ("duplicate", "duplicate", "Duplicate the selected step"),
    ("replace", "replace", "Replace the selected step's screenshot from a file"),
    ("up", "up", "Move the selected step up"),
    ("down", "down", "Move the selected step down"),
    ("delete", "delete", "Remove the selected step(s) (Del)"),
)


def _with_dot(thumb: QPixmap, status: str) -> QPixmap:
    """The thumbnail with a coloured dot in its top-left corner (or unchanged if no status)."""
    token = STATUS_TOKENS.get(status)
    if token is None:
        return thumb
    colour = theme.current_tokens()[token]
    pm = QPixmap(thumb)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QColor("white"))
    p.setBrush(QColor(colour))
    p.drawEllipse(4, 4, 16, 16)
    p.end()
    return pm


class _List(QListWidget):
    dropped = Signal()

    def dropEvent(self, e):
        super().dropEvent(e)
        self.dropped.emit()


class StepListPanel(QWidget):
    currentChanged = Signal(object)  # step id, or None when nothing is selected
    orderChanged = Signal(list)  # all step ids in the new order
    deleteRequested = Signal(list)  # ids of the selected steps
    copyImageRequested = Signal()  # copy the current step's marked-up image
    copyCaptionRequested = Signal()  # copy the current step's caption text
    duplicateRequested = Signal()
    replaceRequested = Signal()
    moveRequested = Signal(int)  # -1 = up, 1 = down
    autoFitRequested = Signal()

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.addLayout(self._build_header())
        self.list = _List()
        self.list.setIconSize(THUMB)
        self.list.setSpacing(3)
        self.list.setWordWrap(True)
        self.list.setDragDropMode(QAbstractItemView.InternalMove)
        self.list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.list.currentItemChanged.connect(lambda cur, _prev: self.currentChanged.emit(self._id(cur)))
        self.list.dropped.connect(lambda: self.orderChanged.emit(self.ids()))
        lay.addWidget(self.list)
        sc = QShortcut(QKeySequence.Delete, self.list, activated=self.request_delete)
        sc.setContext(Qt.WidgetShortcut)  # only when the list has focus
        cp = QShortcut(QKeySequence.Copy, self.list, activated=self.copyImageRequested.emit)
        cp.setContext(Qt.WidgetShortcut)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._show_menu)
        self.list.itemSelectionChanged.connect(self._update_buttons)
        self._update_buttons()

    def _build_header(self) -> QHBoxLayout:
        """ "Steps · N" plus the icon buttons that act on the selected step."""
        row = QHBoxLayout()
        self.title = QLabel("Steps · 0")
        theme.set_role(self.title, "body_strong")
        self.title.setToolTip("Steps (drag to reorder)")
        row.addWidget(self.title, 1)
        colour = theme.current_tokens()["text"]
        self.buttons: dict[str, QToolButton] = {}
        for key, icon_name, tip in (*HEADER_BUTTONS, ("more", "more", "More step commands")):
            btn = QToolButton()
            btn.setIcon(icons.icon(icon_name, colour))
            btn.setToolTip(tip)
            btn.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
            btn.setFocusPolicy(Qt.TabFocus)
            self.buttons[key] = btn
            row.addWidget(btn)
        b = self.buttons
        b["duplicate"].clicked.connect(self.duplicateRequested)
        b["replace"].clicked.connect(self.replaceRequested)
        b["up"].clicked.connect(lambda: self.moveRequested.emit(-1))
        b["down"].clicked.connect(lambda: self.moveRequested.emit(1))
        b["delete"].clicked.connect(self.request_delete)
        menu = QMenu(b["more"])
        menu.addAction("Auto-fit all…", self.autoFitRequested.emit)
        b["more"].setMenu(menu)
        b["more"].setPopupMode(QToolButton.InstantPopup)
        return row

    def _update_buttons(self) -> None:
        """Step buttons need a selected step; Auto-fit needs at least one step."""
        has_selection = bool(self.list.selectedItems())
        for key in ("duplicate", "replace", "up", "down", "delete"):
            self.buttons[key].setEnabled(has_selection)
        self.buttons["more"].setEnabled(self.list.count() > 0)

    def _show_menu(self, pos) -> None:
        menu = self._build_menu(pos)
        if menu:
            menu.exec(self.list.viewport().mapToGlobal(pos))

    def _build_menu(self, pos) -> QMenu | None:
        """Right-click menu for the step under the cursor (same commands as the header buttons)."""
        item = self.list.itemAt(pos)
        if item is None:
            return None
        if not item.isSelected():
            self.list.clearSelection()
            self.list.setCurrentItem(item)
        menu = QMenu(self.list)
        menu.addAction("Copy image", self.copyImageRequested.emit)
        menu.addAction("Copy caption", self.copyCaptionRequested.emit)
        menu.addSeparator()
        menu.addAction("Duplicate", self.duplicateRequested.emit)
        menu.addAction("Replace image…", self.replaceRequested.emit)
        menu.addAction("Move up", lambda: self.moveRequested.emit(-1))
        menu.addAction("Move down", lambda: self.moveRequested.emit(1))
        menu.addSeparator()
        menu.addAction("Delete", self.request_delete)
        return menu

    @staticmethod
    def _id(item: QListWidgetItem | None) -> str | None:
        return item.data(Qt.UserRole) if item else None

    def ids(self) -> list[str]:
        return [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())]

    def current_id(self) -> str | None:
        return self._id(self.list.currentItem())

    def selected_ids(self) -> list[str]:
        return [it.data(Qt.UserRole) for it in self.list.selectedItems()]

    def request_delete(self) -> None:
        ids = self.selected_ids() or ([self.current_id()] if self.current_id() else [])
        if ids:
            self.deleteRequested.emit(ids)

    def set_steps(self, steps: list[Step], current: str | None = None) -> None:
        """Rebuild the list (thumbnails are cached by Qt, so this stays fast)."""
        self.list.blockSignals(True)  # avoid a burst of currentChanged while rebuilding
        self.list.clear()
        for step in steps:
            thumb = QPixmap(step.image_path).scaled(THUMB, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            item = QListWidgetItem("")
            item.setData(Qt.UserRole, step.id)
            item.setData(THUMB_ROLE, thumb)
            item.setSizeHint(QSize(THUMB.width() + 140, THUMB.height() + 10))
            self.list.addItem(item)
        self.refresh_labels(steps)
        self.list.blockSignals(False)
        ids = [s.id for s in steps]
        if current in ids:
            self.list.setCurrentRow(ids.index(current))
        elif steps:
            self.list.setCurrentRow(0)
        else:
            self.currentChanged.emit(None)
        self.title.setText(f"Steps · {len(steps)}")
        self._update_buttons()

    def refresh_labels(self, steps: list[Step]) -> None:
        by_id = {s.id: s for s in steps}
        for i in range(self.list.count()):
            it = self.list.item(i)
            step = by_id.get(it.data(Qt.UserRole))
            if step:
                marks = f"  ✎{len(step.annotations)}" if step.annotations else ""
                it.setText(f"{i + 1}. {step.caption or '(no caption)'}{marks}")
                status = step.extra.get("status", "")
                it.setIcon(QIcon(_with_dot(it.data(THUMB_ROLE), status)))
                it.setToolTip(f"Result: {status.capitalize()}" if status else "")
