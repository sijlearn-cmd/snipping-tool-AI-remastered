"""Left panel: the list of steps with thumbnails. Drag to reorder, Delete to remove.

It shows a list of Steps and reports what the user did (signals); it never
changes the Document itself.
"""

from __future__ import annotations

from PySide6.QtCore import QRect, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QIcon,
    QKeySequence,
    QPainter,
    QPalette,
    QPixmap,
    QShortcut,
    QTextLayout,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPushButton,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc import colours
from snapdoc.gui import icons, theme
from snapdoc.model import Step

THUMB = QSize(96, 54)  # 16:9, about the mockup's 96 x 54
ROW_HEIGHT = 104  # 4 + "Step N" line + 3 caption lines + 4 + result buttons + 4
CAPTION_LINES = 3
THUMB_ROLE = Qt.UserRole + 1  # the plain thumbnail, so the status dot can be redrawn
STATUS_TOKENS = {"pass": "success", "fail": "danger", "blocked": "warning"}  # status -> theme token
CAPTION_ROLE = Qt.UserRole + 3  # caption text (with the mark count) drawn beside the thumbnail
NUMBER_ROLE = Qt.UserRole + 4  # the step's 1-based position, drawn as "Step N"
RESULT_BUTTON_HEIGHT = 28  # px; WCAG 2.2 SC 2.5.8 asks for at least 24 x 24
# (status, label, width) of the result buttons on each row, left to right
RESULT_BUTTONS = (("pass", "✓ Pass", 64), ("fail", "✕ Fail", 56), ("blocked", "–", 32))
RESULT_GAP = 6
NARROW_RESULT_GAP = 4  # used, with narrower buttons, when a row can't hold them at full width
MIN_RESULT_WIDTH = 24  # WCAG 2.2 SC 2.5.8
STATUS_KEYS = {Qt.Key_P: "pass", Qt.Key_F: "fail", Qt.Key_B: "blocked", Qt.Key_0: ""}  # list focus only
STATUS_ROLE = Qt.UserRole + 2  # the step's result ("pass" / "fail" / "blocked" / ""), for the edge bar
EDGE_WIDTH = 3  # px; the result colour bar on the row's left edge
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


def row_button_rects(row: QRect) -> dict[str, QRect]:
    """Where the Pass / Fail / Blocked buttons sit in a row's rectangle (bottom, beside the thumbnail).

    In a row too narrow for the full widths, all three shrink in proportion so none is cut off.
    """
    x = row.left() + THUMB.width() + 14
    y = row.bottom() - 3 - RESULT_BUTTON_HEIGHT
    room = row.right() + 1 - x
    full = sum(width for _status, _label, width in RESULT_BUTTONS)
    gaps = len(RESULT_BUTTONS) - 1
    gap, scale = RESULT_GAP, 1.0
    if room < full + gaps * RESULT_GAP:
        gap = NARROW_RESULT_GAP
        scale = min(1.0, (room - gaps * gap) / full)
    out: dict[str, QRect] = {}
    for status, _label, width in RESULT_BUTTONS:
        width = max(MIN_RESULT_WIDTH, int(width * scale))
        out[status] = QRect(x, y, width, RESULT_BUTTON_HEIGHT)
        x += width + gap
    return out


def elide_lines(text: str, font: QFont, width: int, max_lines: int = CAPTION_LINES) -> list[str]:
    """Word-wrap `text` to `width` px and keep `max_lines` lines; the last one ends in "…" if text was cut."""
    layout = QTextLayout(text, font)
    layout.beginLayout()
    lines: list[tuple[int, int]] = []
    while (line := layout.createLine()).isValid():
        line.setLineWidth(max(width, 1))
        lines.append((line.textStart(), line.textLength()))
    layout.endLayout()
    out = [text[a : a + n].rstrip() for a, n in lines[:max_lines]]
    if len(lines) > max_lines:  # elide the last kept line, together with everything cut after it
        tail = text[lines[max_lines - 1][0] :]
        out[-1] = QFontMetrics(font).elidedText(tail, Qt.ElideRight, max(width, 1))
    return out


class _CaptionDelegate(QStyledItemDelegate):
    """A fixed-height row: thumbnail on the left; "Step N", the caption (3 lines) and result buttons beside it."""

    def sizeHint(self, option, index) -> QSize:
        return QSize(0, ROW_HEIGHT)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""  # the style draws background, selection and icon; the text is ours
        style = opt.widget.style() if opt.widget else None
        if style is not None:
            style.drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        token = STATUS_TOKENS.get(index.data(STATUS_ROLE) or "")
        if token is not None:  # read live so a theme switch shows on the next paint
            painter.fillRect(
                QRect(opt.rect.left(), opt.rect.top(), EDGE_WIDTH, opt.rect.height()),
                QColor(theme.current_tokens()[token]),
            )
        left = opt.rect.left() + THUMB.width() + 14
        role = QPalette.HighlightedText if opt.state & QStyle.State_Selected else QPalette.Text
        painter.save()
        painter.setPen(opt.palette.color(role))
        bold = QFont(opt.font)
        bold.setBold(True)
        painter.setFont(bold)
        line_h = QFontMetrics(opt.font).lineSpacing()
        width = opt.rect.right() - left - 4
        head = QRect(left, opt.rect.top() + 4, width, line_h)
        painter.drawText(head, int(Qt.AlignVCenter | Qt.AlignLeft), f"Step {index.data(NUMBER_ROLE) or ''}")
        painter.setFont(opt.font)
        caption = index.data(CAPTION_ROLE) or ""
        area = QRect(left, head.bottom() + 1, width, line_h * CAPTION_LINES)
        lines = elide_lines(caption, opt.font, area.width())
        painter.drawText(area, int(Qt.AlignTop | Qt.AlignLeft), "\n".join(lines))
        painter.restore()
        self._paint_buttons(painter, opt, index.data(STATUS_ROLE) or "")

    @staticmethod
    def _paint_buttons(painter: QPainter, opt: QStyleOptionViewItem, current: str) -> None:
        """Pass / Fail / Blocked: the current one filled with its theme colour, the others outlined."""
        tokens = theme.current_tokens()
        rects = row_button_rects(opt.rect)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setFont(opt.font)
        for status, label, _w in RESULT_BUTTONS:
            rect = rects[status]
            if status == current:
                fill = tokens[STATUS_TOKENS[status]]
                ink = max(
                    (tokens["on_accent"], tokens["text"], tokens["window"]),
                    key=lambda c: colours.contrast_ratio(c, fill),
                )
                border = fill
            else:
                fill, ink, border = tokens["panel"], tokens["text"], tokens["border_strong"]
            painter.setPen(QColor(border))
            painter.setBrush(QColor(fill))
            painter.drawRoundedRect(
                rect.adjusted(0, 0, -1, -1), theme.RADIUS["control"], theme.RADIUS["control"]
            )
            painter.setPen(QColor(ink))
            painter.drawText(rect, int(Qt.AlignCenter), label)
        painter.restore()


class _List(QListWidget):
    dropped = Signal()
    statusRequested = Signal(str, str)  # step id, new status ("" clears)

    def _request(self, item: QListWidgetItem | None, status: str) -> None:
        """Ask for `status` on `item`; asking for the one it already has clears it."""
        if item is not None:
            sid = item.data(Qt.UserRole)
            has = item.data(STATUS_ROLE) or ""
            self.statusRequested.emit(sid, "" if status == has else status)

    def mousePressEvent(self, e):
        item = self.itemAt(e.position().toPoint())
        if item is not None and e.button() == Qt.LeftButton:
            for status, rect in row_button_rects(self.visualItemRect(item)).items():
                if rect.contains(e.position().toPoint()):
                    self._request(item, status)
                    return  # a button press doesn't select or start a drag
        super().mousePressEvent(e)

    def keyPressEvent(self, e):
        if not e.modifiers() & ~Qt.KeypadModifier and e.key() in STATUS_KEYS:
            self._request(self.currentItem(), STATUS_KEYS[e.key()])
            return
        super().keyPressEvent(e)

    def dropEvent(self, e):
        super().dropEvent(e)
        self.dropped.emit()


class StepListPanel(QWidget):
    currentChanged = Signal(object)  # step id, or None when nothing is selected
    orderChanged = Signal(list)  # all step ids in the new order
    deleteRequested = Signal(list)  # ids of the selected steps
    undoDeleteRequested = Signal()  # put the last deleted step(s) back
    copyImageRequested = Signal()  # copy the current step's marked-up image
    copyCaptionRequested = Signal()  # copy the current step's caption text
    copyTextRequested = Signal()  # read the text off the current step's image and copy it
    duplicateRequested = Signal()
    replaceRequested = Signal()
    moveRequested = Signal(int)  # -1 = up, 1 = down
    autoFitRequested = Signal()
    statusRequested = Signal(str, str)  # step id, "pass" / "fail" / "blocked", or "" to clear

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.addLayout(self._build_header())
        self.list = _List()
        self.list.setIconSize(THUMB)
        self.list.setSpacing(3)
        self.list.setItemDelegate(_CaptionDelegate(self.list))
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setTextElideMode(Qt.ElideRight)
        self.list.setDragDropMode(QAbstractItemView.InternalMove)
        self.list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.list.currentItemChanged.connect(lambda cur, _prev: self.currentChanged.emit(self._id(cur)))
        self.list.statusRequested.connect(self.statusRequested)
        self.list.dropped.connect(lambda: self.orderChanged.emit(self.ids()))
        lay.addWidget(self.list)
        self.undo_btn = QPushButton("Undo delete")
        self.undo_btn.setToolTip("Put the last deleted step(s) back")
        self.undo_btn.clicked.connect(self.undoDeleteRequested)
        self.undo_btn.hide()
        lay.addWidget(self.undo_btn)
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
        self.buttons: dict[str, QToolButton] = {}
        for key, icon_name, tip in (*HEADER_BUTTONS, ("more", "more", "More step commands")):
            btn = QToolButton()
            btn.setProperty("icon_name", icon_name)
            btn.setToolTip(tip)
            btn.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
            btn.setFocusPolicy(Qt.TabFocus)
            self.buttons[key] = btn
            row.addWidget(btn)
        self.retint()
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
        menu.addAction("Copy text", self.copyTextRequested.emit)
        menu.addSeparator()
        menu.addAction("Duplicate", self.duplicateRequested.emit)
        menu.addAction("Replace image…", self.replaceRequested.emit)
        menu.addAction("Move up", lambda: self.moveRequested.emit(-1))
        menu.addAction("Move down", lambda: self.moveRequested.emit(1))
        menu.addSeparator()
        menu.addAction("Delete", self.request_delete)
        return menu

    def retint(self) -> None:
        """Redraw the header icons in the current theme's text colour (call after a theme change)."""
        colour = theme.current_tokens()["text"]
        for btn in self.buttons.values():
            btn.setIcon(icons.icon(btn.property("icon_name"), colour))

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

    def set_undo_available(self, available: bool) -> None:
        self.undo_btn.setVisible(available)

    def set_steps(self, steps: list[Step], current: str | None = None) -> None:
        """Rebuild the list (thumbnails are cached by Qt, so this stays fast)."""
        self.list.blockSignals(True)  # avoid a burst of currentChanged while rebuilding
        self.list.clear()
        for step in steps:
            thumb = QPixmap(step.image_path).scaled(THUMB, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            item = QListWidgetItem("")
            item.setData(Qt.UserRole, step.id)
            item.setData(THUMB_ROLE, thumb)
            item.setSizeHint(QSize(0, ROW_HEIGHT))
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
                it.setData(CAPTION_ROLE, f"{step.caption or '(no caption)'}{marks}")
                it.setData(NUMBER_ROLE, i + 1)
                status = step.extra.get("status", "")
                it.setIcon(QIcon(_with_dot(it.data(THUMB_ROLE), status)))
                it.setData(STATUS_ROLE, status)
                result = f"Result: {status.capitalize()}" if status else ""
                it.setToolTip("\n".join(t for t in (step.caption, result) if t))
                spoken = f"Step {i + 1}: {step.caption or 'no caption'}"
                it.setData(Qt.AccessibleTextRole, f"{spoken}. {result}" if result else spoken)
