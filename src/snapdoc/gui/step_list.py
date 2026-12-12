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
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc.gui import icons, theme
from snapdoc.model import Step

THUMB = QSize(96, 54)  # 16:9, about the mockup's 96 x 54
CAPTION_LINES = 3  # the whole caption shows, up to three lines
RESULT_HEIGHT = 28  # px; the Pass / Fail / Blocked buttons (WCAG 2.2 SC 2.5.8 asks for 24)
ROW_HEIGHT = 86  # 4 + three caption lines + 4 + the result buttons + 4
THUMB_ROLE = Qt.UserRole + 1  # the plain thumbnail, so the status dot can be redrawn
STATUS_TOKENS = {"pass": "success", "fail": "danger", "blocked": "warning"}  # status -> theme token
STATUS_ROLE = Qt.UserRole + 2  # the step's result ("pass" / "fail" / "blocked" / ""), for the edge bar
EDGE_WIDTH = 3  # px; the result colour bar on the row's left edge
BUTTON_SIZE = 28
# (status, button text, tooltip) of the buttons on every row; the text carries the meaning, not only the colour
RESULT_BUTTONS = (
    ("pass", "✓ Pass", "Mark this step Pass (P)"),
    ("fail", "✕ Fail", "Mark this step Fail (F)"),
    ("blocked", "–", "Mark this step Blocked (B)"),
)
STATUS_KEYS = {Qt.Key_P: "pass", Qt.Key_F: "fail", Qt.Key_B: "blocked", Qt.Key_0: ""}  # list focused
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
    """A fixed-height row: thumbnail on the left, the caption beside it in at most three lines.

    The Pass / Fail / Blocked buttons are a widget over the bottom of the row (see `_RowResults`).
    """

    def sizeHint(self, option, index) -> QSize:
        return QSize(0, ROW_HEIGHT)

    def updateEditorGeometry(self, editor, option, index) -> None:
        """The row's result buttons sit under the caption: the right of the thumbnail, full height."""
        left = option.rect.left() + THUMB.width() + 14
        editor.setGeometry(QRect(left, option.rect.top(), option.rect.right() - left, option.rect.height()))

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        text, opt.text = opt.text, ""  # the style draws background, selection and icon; the text is ours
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
        area = QRect(
            left, opt.rect.top() + 4, opt.rect.right() - left - 4, opt.rect.height() - 12 - RESULT_HEIGHT
        )
        role = QPalette.HighlightedText if opt.state & QStyle.State_Selected else QPalette.Text
        painter.save()
        painter.setPen(opt.palette.color(role))
        painter.setFont(opt.font)
        lines = elide_lines(text, opt.font, area.width())
        painter.drawText(area, int(Qt.AlignTop | Qt.AlignLeft), "\n".join(lines))
        painter.restore()


class _RowResults(QWidget):
    """The three result buttons of one row, laid over the bottom of the row's right-hand side."""

    clicked = Signal(str)  # the status that was clicked

    def __init__(self) -> None:
        super().__init__()
        self.setAttribute(Qt.WA_TranslucentBackground)
        # no mouse attribute: clicks outside the buttons are ignored here, so they propagate to the list
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 4, 4)
        outer.addStretch(1)
        row = QHBoxLayout()
        row.setSpacing(theme.SPACING["xs"])
        outer.addLayout(row)
        self.buttons: dict[str, QToolButton] = {}
        for status, text, tip in RESULT_BUTTONS:
            btn = QToolButton()
            btn.setText(text)
            btn.setToolTip(tip)
            btn.setAccessibleName(status.capitalize())
            btn.setFocusPolicy(Qt.NoFocus)  # the keys P / F / B / 0 are the keyboard way
            btn.setMinimumSize(28 if status == "blocked" else 48, RESULT_HEIGHT)
            btn.clicked.connect(lambda _=False, st=status: self.clicked.emit(st))
            self.buttons[status] = btn
            row.addWidget(btn)
        row.addStretch(1)

    def show_status(self, status: str) -> None:
        """Fill the button of `status` with its theme colour; outline the others."""
        t = theme.current_tokens()
        radius = theme.RADIUS["control"]
        for st, btn in self.buttons.items():
            filled = st == status
            colour = t[STATUS_TOKENS[st]]
            if filled:
                ink = t["on_accent"] if QColor(colour).lightness() < 140 else t["canvas"]
                css = f"background: {colour}; color: {ink}; border: 1px solid {colour}; font-weight: 600;"
            else:
                css = f"background: transparent; color: {t['text']}; border: 1px solid {t['border_strong']};"
            btn.setStyleSheet(f"QToolButton {{ {css} border-radius: {radius}px; padding: 0 4px; }}")
            btn.setProperty("filled", filled)
            btn.setChecked(False)


class _List(QListWidget):
    dropped = Signal()
    statusKey = Signal(str)  # P / F / B (a status) or 0 (""), pressed while the list has focus

    def keyPressEvent(self, e):
        plain = not (e.modifiers() & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))
        if plain and e.key() in STATUS_KEYS:
            self.statusKey.emit(STATUS_KEYS[e.key()])
            return
        super().keyPressEvent(e)

    def dropEvent(self, e):
        super().dropEvent(e)
        self.dropped.emit()


class StepListPanel(QWidget):
    currentChanged = Signal(object)  # step id, or None when nothing is selected
    orderChanged = Signal(list)  # all step ids in the new order
    deleteRequested = Signal(list)  # ids of the selected steps
    copyImageRequested = Signal()  # copy the current step's marked-up image
    copyCaptionRequested = Signal()  # copy the current step's caption text
    copyTextRequested = Signal()  # read the text off the current step's image and copy it
    duplicateRequested = Signal()
    replaceRequested = Signal()
    moveRequested = Signal(int)  # -1 = up, 1 = down
    statusRequested = Signal(str, str)  # step id, "pass" / "fail" / "blocked", or "" to clear
    autoFitRequested = Signal()

    def __init__(self):
        super().__init__()
        self._results: dict[str, _RowResults] = {}  # step id -> that row's buttons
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
        self.list.dropped.connect(lambda: self.orderChanged.emit(self.ids()))
        self.list.statusKey.connect(self._on_status_key)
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

    def _on_status_key(self, status: str) -> None:
        if sid := self.current_id():
            self.statusRequested.emit(sid, status)

    def _on_row_clicked(self, sid: str, status: str) -> None:
        """Clicking the filled button clears the result; any other button sets it."""
        widget = self._results.get(sid)
        filled = widget is not None and widget.buttons[status].property("filled") is True
        self.statusRequested.emit(sid, "" if filled else status)

    def row_buttons(self, sid: str) -> dict[str, QToolButton]:
        """The Pass / Fail / Blocked buttons of the row for step `sid`."""
        return self._results[sid].buttons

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
        for row in self._results.values():  # the result buttons read theme colours too
            filled = next((st for st, b in row.buttons.items() if b.property("filled") is True), "")
            row.show_status(filled)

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
        self._results = {}
        for step in steps:
            thumb = QPixmap(step.image_path).scaled(THUMB, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            item = QListWidgetItem("")
            item.setData(Qt.UserRole, step.id)
            item.setData(THUMB_ROLE, thumb)
            item.setSizeHint(QSize(0, ROW_HEIGHT))
            self.list.addItem(item)
            row = _RowResults()
            row.clicked.connect(lambda st, sid=step.id: self._on_row_clicked(sid, st))
            self._results[step.id] = row
            self.list.setItemWidget(item, row)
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
                it.setData(STATUS_ROLE, status)
                if (row := self._results.get(step.id)) is not None:
                    row.show_status(status)
                result = f"Result: {status.capitalize()}" if status else ""
                it.setToolTip("\n".join(t for t in (step.caption, result) if t))
                spoken = f"Step {i + 1}: {step.caption or 'no caption'}"
                it.setData(Qt.AccessibleTextRole, f"{spoken}. {result}" if result else spoken)
