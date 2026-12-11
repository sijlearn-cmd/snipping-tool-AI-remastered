"""One Export dialog: the format, the report options and a small picture of the page (card 80).

`choice()` gives (format, settings) after OK, or None after Cancel. The dialog edits a copy of the
settings, so Cancel changes nothing. Export opens it (`export_flow`, card 81).
"""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QRectF, QSettings, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from snapdoc.export.page_sketch import Box, sketch
from snapdoc.export.templates import STANDARD, ReportTemplate
from snapdoc.gui import icons, theme
from snapdoc.gui.export_flow import DEFAULT_FORMAT, FORMAT_LABELS, FORMATS, ORIGINAL_KINDS
from snapdoc.gui.report_form import ReportForm
from snapdoc.model import ReportSettings

SIZE_KEY = "export/dialog_size"
DEFAULT_SIZE = (880, 620)
MIN_SIZE = (720, 520)
FORMAT_ROW_HEIGHT = 32
FORMAT_ICONS = {"docx": "word", "pdf": "pdf", "html": "html", "md": "markdown", "json": "json"}
LAYOUT_TIP = "Applies to Word, PDF and HTML reports."
# box kind -> theme token used to fill it
FILLS = {
    "header": "divider",
    "footer": "divider",
    "cover_title": "accent_subtle",
    "screenshot": "accent_subtle",
    "caption": "divider",
    "watermark": "danger_subtle",
}


class PageSketch(QWidget):
    """Paints the boxes from `sketch(...)` on a page-shaped sheet."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.template: ReportTemplate = STANDARD
        self.boxes: list[Box] = []
        self.setMinimumSize(200, 260)

    def show_layout(self, template: ReportTemplate, settings: ReportSettings) -> None:
        self.template = template
        self.boxes = sketch(template, settings, first_page=True)
        self.update()

    def _sheet(self) -> QRectF:
        pw, ph = self.template.page_size_in()
        pad = 8
        scale = min((self.width() - 2 * pad) / pw, (self.height() - 2 * pad) / ph)
        w, h = pw * scale, ph * scale
        return QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h)

    def paintEvent(self, _event) -> None:
        tokens = theme.current_tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        sheet = self._sheet()
        p.setPen(QPen(QColor(tokens["border"])))
        p.setBrush(QColor(tokens["panel"]))
        p.drawRect(sheet)
        p.setPen(Qt.NoPen)
        for b in self.boxes:
            p.setBrush(QColor(tokens[FILLS.get(b.kind, "divider")]))
            p.drawRoundedRect(
                QRectF(
                    sheet.x() + b.x * sheet.width(),
                    sheet.y() + b.y * sheet.height(),
                    b.w * sheet.width(),
                    b.h * sheet.height(),
                ),
                2,
                2,
            )
        p.end()


class ExportDialog(QDialog):
    def __init__(
        self,
        settings: ReportSettings,
        templates: dict[str, ReportTemplate],
        kind: str = DEFAULT_FORMAT,
        parent: QWidget | None = None,
        qs: QSettings | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Export")
        self._qs = qs if qs is not None else QSettings()
        self._templates = templates
        self._settings = replace(settings)  # edits go to this copy; Cancel leaves the caller's alone
        self._choice: tuple[str, ReportSettings] | None = None

        self.formats = QListWidget()
        tokens = theme.current_tokens()
        for key in FORMATS:
            item = QListWidgetItem(icons.icon(FORMAT_ICONS.get(key, key), tokens["text"]), FORMAT_LABELS[key])
            item.setData(Qt.UserRole, key)
            item.setSizeHint(QSize(0, FORMAT_ROW_HEIGHT))
            self.formats.addItem(item)
        self.formats.setFixedWidth(150)
        self.formats.setStyleSheet(
            f"QListWidget::item:selected {{ background: {tokens['accent_subtle']};"
            f" color: {tokens['text']}; }}"
        )

        self.form = ReportForm(templates, sections={"report"})
        self.form.set_settings(self._settings)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(self.form)
        # the form's own minimum width is honoured, so no field is squeezed or hidden
        scroll.setMinimumWidth(
            self.form.minimumSizeHint().width() + scroll.verticalScrollBar().sizeHint().width()
        )
        self.sketch_widget = PageSketch()
        self.sketch_widget.setFixedWidth(260)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        row = QHBoxLayout()
        row.addWidget(self.formats)
        row.addWidget(scroll, 3)
        row.addWidget(self.sketch_widget)
        col = QVBoxLayout(self)
        col.addLayout(row)
        col.addWidget(buttons)

        self.form.changed.connect(self._refresh)
        self.formats.currentRowChanged.connect(lambda _row: self._kind_changed())
        self.select_kind(kind)
        self._refresh()
        self.setMinimumSize(*MIN_SIZE)
        self.resize(self._start_size())

    def _start_size(self) -> QSize:
        """The saved size (or the default), never larger than the screen's usable area."""
        w, h = DEFAULT_SIZE
        saved = self._qs.value(SIZE_KEY)
        try:
            w, h = int(saved[0]), int(saved[1])
        except (TypeError, ValueError, IndexError, KeyError):
            pass
        screen = self.screen() or QGuiApplication.primaryScreen()
        if screen is not None:
            avail = screen.availableGeometry()
            w = min(w, int(avail.width() * 0.9))
            h = min(h, int(avail.height() * 0.9))
        return QSize(max(w, 1), max(h, 1))

    def done(self, result: int) -> None:
        self._qs.setValue(SIZE_KEY, [self.width(), self.height()])
        super().done(result)

    def select_kind(self, kind: str) -> None:
        keys = list(FORMATS)
        self.formats.setCurrentRow(keys.index(kind) if kind in keys else keys.index(DEFAULT_FORMAT))

    def kind(self) -> str:
        item = self.formats.currentItem()
        return item.data(Qt.UserRole) if item else DEFAULT_FORMAT

    def _kind_changed(self) -> None:
        text_only = self.kind() in ORIGINAL_KINDS
        f = self.form
        for w in (f.f_per_page, f.f_cover, f.f_wm_on, f.f_wm_text, f.f_quality):
            w.setEnabled(not text_only)
            w.setToolTip(LAYOUT_TIP if text_only else "")
        if not text_only:  # restore the tooltips the form sets itself
            f.f_per_page.setToolTip("Screenshots on each page of the Word / PDF report")
            f.f_quality.setToolTip(
                "Word, PDF and HTML reports. Markdown and JSON keep the original screenshots."
            )
        self.sketch_widget.setEnabled(not text_only)

    def _refresh(self) -> None:
        s = self.form.settings()
        template = self._templates.get(s.template) or next(iter(self._templates.values()), STANDARD)
        self.sketch_widget.show_layout(template, s)

    def accept(self) -> None:
        self._choice = (self.kind(), self.form.settings())
        super().accept()

    def choice(self) -> tuple[str, ReportSettings] | None:
        """(format, settings) after OK; None after Cancel or before the dialog closed."""
        return self._choice
