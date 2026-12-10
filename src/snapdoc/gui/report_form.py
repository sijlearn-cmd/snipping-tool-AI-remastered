"""The report settings form as flat cards (title, tester, header/footer, watermark, template...).

A reusable widget: the header strip shows its "header" rows, the Export dialog its "report" rows. It edits a
ReportSettings object and emits `changed` after every edit. `sections` picks which rows show:
"header" = test case ID, tester, environment; "report" = everything else (title included).
To add a setting: add the field to ReportSettings (model.py), then one row in _build(), one line in
_make_fields(), and one line each in _read() and set_settings().
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from snapdoc.export.common import logo_file
from snapdoc.export.image_quality import DEFAULT_QUALITY, QUALITIES
from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.theme import set_role
from snapdoc.model import ReportSettings

LOGO_FILTER = "Images (*.png *.jpg *.jpeg)"
SECTIONS = ("header", "report")  # the values `sections` may hold


class ReportForm(QWidget):
    changed = Signal()

    def __init__(
        self,
        templates: dict[str, ReportTemplate],
        sections: set[str] | frozenset[str] | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._templates = templates
        self._sections = set(SECTIONS if sections is None else sections)
        self._settings = ReportSettings()
        self._loading = False
        self._make_fields(templates)
        self._build()
        self._connect()

    def settings(self) -> ReportSettings:
        """The settings being edited (edits are written into this same object)."""
        return self._settings

    def _build(self) -> None:
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        report = self._card("Report", col)
        self._field(report, "Title", self.f_title)
        self._field(report, "Test case ID", self.f_case, "header")
        self._field(report, "Tester", self.f_tester, "header")
        self._field(report, "Environment", self.f_env, "header")
        self._field(report, "Description", self.f_desc)
        self._field(report, "Image quality", self.f_quality)
        layout = self._card("Layout", col)
        self._field(layout, "Header", self.f_header)
        self._field(layout, "Footer", self.f_footer)
        self._field(layout, "Template", self.f_template)
        layout.addWidget(self.f_cover)
        layout.addWidget(self.f_toc)
        self._field(layout, "Screenshots per page", self.f_per_page)
        self._field(layout, "Logo", self._build_logo_row())
        for box in (self.f_ts, self.f_pn, self.f_env_info):
            layout.addWidget(box)
        wm = self._card("Watermark", col)
        wm.addWidget(self.f_wm_on)
        self._field(wm, "Watermark text", self.f_wm_text)
        col.addStretch(1)  # spare height goes to the bottom, not into the rows
        # no horizontal scrolling: the long check box texts may use the pane's width but must not force it wider
        for cb in self.findChildren(QCheckBox):
            cb.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

    def _connect(self) -> None:
        for w in (
            self.f_title,
            self.f_case,
            self.f_tester,
            self.f_env,
            self.f_header,
            self.f_footer,
            self.f_wm_text,
        ):
            w.textChanged.connect(self._on_edit)
        self.f_desc.textChanged.connect(self._on_edit)
        self.f_template.currentIndexChanged.connect(self._on_edit)
        self.f_per_page.currentIndexChanged.connect(self._on_edit)
        self.f_quality.currentIndexChanged.connect(self._on_edit)
        for w in (self.f_wm_on, self.f_ts, self.f_pn, self.f_env_info, self.f_cover, self.f_toc):
            w.toggled.connect(self._on_edit)

    def _make_fields(self, templates: dict[str, ReportTemplate]) -> None:
        self.f_title = QLineEdit()
        self.f_tester = QLineEdit()
        self.f_case = QLineEdit()
        self.f_case.setPlaceholderText("e.g. TC-104 (optional)")
        self.f_env = QLineEdit()
        self.f_env.setPlaceholderText("e.g. Chrome 131 / Staging")
        self.f_desc = QPlainTextEdit()
        self.f_desc.setPlaceholderText("What this test covers (optional)")
        self.f_desc.setMaximumHeight(90)
        self.f_header = QLineEdit()
        self.f_header.setPlaceholderText("Defaults to the title")
        self.f_footer = QLineEdit()
        self.f_footer.setPlaceholderText("e.g. Confidential – Internal use")
        self.f_template = QComboBox()
        self.f_template.setToolTip("Page size, orientation, margins and colours of the exported report")
        for t in templates.values():
            self.f_template.addItem(t.name, t.id)
        self.f_wm_on = QCheckBox("Show watermark")
        self.f_wm_text = QLineEdit()
        self.f_ts = QCheckBox("Show capture time on each step")
        self.f_pn = QCheckBox("Page numbers in footer")
        self.f_env_info = QCheckBox("Include OS, screens and SnapDoc version")
        self.f_cover = QCheckBox("Cover page")
        self.f_toc = QCheckBox("Table of contents")
        self.f_per_page = QComboBox()
        self.f_per_page.setToolTip("Screenshots on each page of the Word / PDF report")
        self.f_per_page.addItem("1", 1)
        self.f_per_page.addItem("2", 2)

        self.f_quality = QComboBox()
        self.f_quality.setToolTip(
            "Word, PDF and HTML reports. Markdown and JSON keep the original screenshots."
        )
        for q in QUALITIES.values():
            self.f_quality.addItem(q.label, q.id)

    def _card(self, title: str, parent: QVBoxLayout) -> QVBoxLayout:
        """A flat card: one border (drawn by the theme's `card` rule), a heading, then the rows."""
        box = QGroupBox(title)
        box.setProperty("card", "true")  # the theme's QGroupBox[card="true"] rule styles it
        set_role(box, "body_strong")
        v = QVBoxLayout(box)
        v.setSpacing(6)
        parent.addWidget(box)
        return v

    def _field(self, box: QVBoxLayout, label: str, widget: QWidget, section: str = "report") -> None:
        """Label above its field; hidden together when the caller did not ask for this section."""
        caption = QLabel(label)
        box.addWidget(caption)
        box.addWidget(widget)
        if section not in self._sections:
            caption.hide()
            widget.hide()

    def _build_logo_row(self) -> QWidget:
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        self.f_logo_name = QLabel("No logo")
        self.f_logo_choose = QPushButton("Choose…")
        self.f_logo_clear = QPushButton("Clear")
        self.f_logo_choose.clicked.connect(self.choose_logo)
        self.f_logo_clear.clicked.connect(self.clear_logo)
        h.addWidget(self.f_logo_name, 1)
        h.addWidget(self.f_logo_choose)
        h.addWidget(self.f_logo_clear)
        self.f_logo_warning = QLabel("")
        set_role(self.f_logo_warning, "danger")
        self.f_logo_warning.setWordWrap(True)
        self.f_logo_warning.hide()
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(0, 0, 0, 0)
        v.addWidget(row)
        v.addWidget(self.f_logo_warning)
        return box

    def choose_logo(self) -> None:
        """Pick a PNG/JPEG logo for this report; an unreadable file only shows a warning."""
        path, _ = QFileDialog.getOpenFileName(self, "Choose logo", "", LOGO_FILTER)
        if not path:
            return
        probe = ReportSettings(logo_path=path)
        template = next(iter(self._templates.values()))
        if logo_file(probe, template) is None:
            self.f_logo_warning.setText(f"Can't use {Path(path).name}: not a readable image.")
            self.f_logo_warning.show()
            return
        self.f_logo_warning.hide()
        self._settings.logo_path = path
        self._show_logo()
        self.changed.emit()

    def clear_logo(self) -> None:
        self._settings.logo_path = ""
        self.f_logo_warning.hide()
        self._show_logo()
        self.changed.emit()

    def _show_logo(self) -> None:
        p = self._settings.logo_path
        self.f_logo_name.setText(Path(p).name if p else "No logo")
        self.f_logo_name.setToolTip(p)
        self.f_logo_clear.setEnabled(bool(p))

    def _on_edit(self, *_):
        if self._loading:
            return
        self._read()
        self.changed.emit()

    def _read(self) -> None:
        s = self._settings
        s.title = self.f_title.text()
        s.test_case_id = self.f_case.text()
        s.tester = self.f_tester.text()
        s.environment = self.f_env.text()
        s.description = self.f_desc.toPlainText()
        s.header_text = self.f_header.text()
        s.footer_text = self.f_footer.text()
        s.template = self.f_template.currentData() or "standard"
        s.watermark_on = self.f_wm_on.isChecked()
        s.watermark_text = self.f_wm_text.text()
        s.show_timestamps = self.f_ts.isChecked()
        s.page_numbers = self.f_pn.isChecked()
        s.include_env_info = self.f_env_info.isChecked()
        s.cover_page = self.f_cover.isChecked()
        s.table_of_contents = self.f_toc.isChecked()
        s.steps_per_page = self.f_per_page.currentData() or 1
        s.image_quality = self.f_quality.currentData() or DEFAULT_QUALITY

    def set_settings(self, s: ReportSettings) -> None:
        """Show these settings; later edits are written into the same object."""
        self._loading = True
        self._settings = s
        self.f_title.setText(s.title)
        self.f_case.setText(s.test_case_id)
        self.f_tester.setText(s.tester)
        self.f_env.setText(s.environment)
        self.f_desc.setPlainText(s.description)
        self.f_header.setText(s.header_text)
        self.f_footer.setText(s.footer_text)
        i = self.f_template.findData(s.template)
        self.f_template.setCurrentIndex(max(0, i))
        self.f_wm_on.setChecked(s.watermark_on)
        self.f_wm_text.setText(s.watermark_text)
        self.f_ts.setChecked(s.show_timestamps)
        self.f_pn.setChecked(s.page_numbers)
        self.f_env_info.setChecked(s.include_env_info)
        self.f_cover.setChecked(s.cover_page)
        self.f_toc.setChecked(s.table_of_contents)
        self.f_per_page.setCurrentIndex(max(0, self.f_per_page.findData(s.steps_per_page)))
        self.f_quality.setCurrentIndex(max(0, self.f_quality.findData(s.image_quality)))
        self.f_logo_warning.hide()
        self._show_logo()
        self._loading = False
