"""Left panel: the list of steps with thumbnails. Drag to reorder, Delete to remove.

It shows a list of Steps and reports what the user did (signals); it never
changes the Document itself.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QKeySequence, QPainter, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QVBoxLayout,
    QWidget,
)

from snapdoc.model import Step

THUMB = QSize(160, 96)
THUMB_ROLE = Qt.UserRole + 1  # the plain thumbnail, so the status dot can be redrawn
STATUS_COLOURS = {"pass": "#2e9d4f", "fail": "#d23c3c", "blocked": "#e69a1c"}


def _with_dot(thumb: QPixmap, status: str) -> QPixmap:
    """The thumbnail with a coloured dot in its top-left corner (or unchanged if no status)."""
    colour = STATUS_COLOURS.get(status)
    if colour is None:
        return thumb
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

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.addWidget(QLabel("<b>Steps</b>  <span style='color:#888'>(drag to reorder)</span>"))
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

    def _show_menu(self, pos) -> None:
        menu = self._build_menu(pos)
        if menu:
            menu.exec(self.list.viewport().mapToGlobal(pos))

    def _build_menu(self, pos) -> QMenu | None:
        """Right-click menu: Copy image, Copy caption, Delete (acts on the step under the cursor)."""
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
