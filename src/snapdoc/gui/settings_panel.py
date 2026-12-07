"""Right panel: the report settings form (title, tester, header/footer, watermark, template...).

It edits a ReportSettings object and emits `changed` after every edit. To add a
setting: add the field to ReportSettings (model.py), then one row in _build()
and one line each in _read() and set_settings().
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc import APP_NAME
from snapdoc.export.common import logo_file
from snapdoc.export.image_quality import DEFAULT_QUALITY, QUALITIES
from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.theme import set_role
from snapdoc.model import ReportSettings

COLLAPSED_KEY = "ui/settings_collapsed"  # QSettings key: is the panel folded to a strip?
STRIP_WIDTH = 48  # px wide when collapsed: the 32 px button plus the group box border and padding
BUTTON_SIZE = 32  # px, the collapse/expand button (square)
MIN_BODY_WIDTH = 300  # px, the narrowest the scrolling boxes get
LOGO_FILTER = "Images (*.png *.jpg *.jpeg)"


class SettingsPanel(QGroupBox):
    changed = Signal()
    collapsedChanged = Signal(bool)  # True when folded to the strip

    def __init__(self, templates: dict[str, ReportTemplate], qs: QSettings | None = None):
        super().__init__()  # no group box title: the header row below shows it
        self.qs = qs or QSettings(APP_NAME, APP_NAME)
        self.settings = ReportSettings()
        self._templates = templates
        self._loading = False
        self._build(templates)
        self.set_collapsed(str(self.qs.value(COLLAPSED_KEY, "false")).lower() == "true", save=False)

    def is_collapsed(self) -> bool:
        return self._collapsed

    def set_collapsed(self, collapsed: bool, save: bool = True) -> None:
        """Fold the panel to a thin strip (only the button stays) or open it again; remembered."""
        self._collapsed = collapsed
        self.body.setVisible(not collapsed)
        self.title_label.setVisible(not collapsed)
        self.layout().setContentsMargins(*((2, 2, 2, 2) if collapsed else (4, 4, 4, 4)))
        # the theme's group box padding would squeeze the strip to nothing: drop it while folded (no colours here)
        self.setStyleSheet("QGroupBox { padding: 0px; margin-top: 0px; }" if collapsed else "")
        self.chevron.setArrowType(Qt.LeftArrow if collapsed else Qt.RightArrow)
        label = "Show report settings" if collapsed else "Hide report settings"
        self.chevron.setToolTip(label)
        self.chevron.setAccessibleName(label)
        self.setMaximumWidth(STRIP_WIDTH if collapsed else 16777215)  # 16777215 = Qt's "no limit"
        if save:
            self.qs.setValue(COLLAPSED_KEY, collapsed)
        self.collapsedChanged.emit(collapsed)

    def _build(self, templates: dict[str, ReportTemplate]) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 4, 4, 4)
        header = QHBoxLayout()  # one row: title on the left, the toggle button at the right end
        self.title_label = QLabel("Report settings")
        set_role(self.title_label, "body_strong")
        self.chevron = QToolButton()
        self.chevron.setAutoRaise(True)
        self.chevron.setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
        self.chevron.setFocusPolicy(Qt.TabFocus)
        self.chevron.clicked.connect(lambda: self.set_collapsed(not self._collapsed))
        header.addWidget(self.title_label, 1)
        header.addWidget(self.chevron, 0, Qt.AlignRight)
        outer.addLayout(header)
        self.body = QScrollArea()  # the three boxes scroll here; the header row above never does
        self.body.setWidgetResizable(True)
        self.body.setFrameShape(QFrame.NoFrame)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        outer.addWidget(self.body, 1)
        outer.addStretch(0)  # while folded, pushes the button to the top of the strip
        self._make_fields(templates)
        content = QWidget()
        col = QVBoxLayout(content)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        report = self._box("Report", col)
        self._field(report, "Title", self.f_title)
        self._field(report, "Test case ID", self.f_case)
        self._field(report, "Tester", self.f_tester)
        self._field(report, "Environment", self.f_env)
        self._field(report, "Description", self.f_desc)
        self._field(report, "Image quality", self.f_quality)
        layout = self._box("Layout", col)
        self._field(layout, "Header", self.f_header)
        self._field(layout, "Footer", self.f_footer)
        self._field(layout, "Template", self.f_template)
        layout.addWidget(self.f_cover)
        layout.addWidget(self.f_toc)
        self._field(layout, "Screenshots per page", self.f_per_page)
        self._field(layout, "Logo", self._build_logo_row())
        for box in (self.f_ts, self.f_pn, self.f_env_info):
            layout.addWidget(box)
        wm = self._box("Watermark", col)
        wm.addWidget(self.f_wm_on)
        self._field(wm, "Watermark text", self.f_wm_text)
        col.addStretch(1)  # spare height goes to the bottom, not into the rows
        self.body.setWidget(content)
        # no horizontal scrolling: the long check box texts may use the pane's width but must not force it wider
        for cb in content.findChildren(QCheckBox):
            cb.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.body.setMinimumWidth(MIN_BODY_WIDTH)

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

    def _box(self, title: str, parent: QVBoxLayout) -> QVBoxLayout:
        """A titled box (rounded by the theme) inside the scrolling column; returns its layout."""
        box = QGroupBox(title)
        set_role(box, "body_strong")
        # tighter than the theme's 12 px padding so the longest check box fits a 320 px pane (no colours here)
        box.setStyleSheet("QGroupBox { padding: 4px; padding-top: 10px; }")
        v = QVBoxLayout(box)
        v.setSpacing(6)
        parent.addWidget(box)
        return v

    @staticmethod
    def _field(box: QVBoxLayout, label: str, widget: QWidget) -> None:
        """Label above its field (check boxes carry their own text and are added directly)."""
        box.addWidget(QLabel(label))
        box.addWidget(widget)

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
        self.settings.logo_path = path
        self._show_logo()
        self.changed.emit()

    def clear_logo(self) -> None:
        self.settings.logo_path = ""
        self.f_logo_warning.hide()
        self._show_logo()
        self.changed.emit()

    def _show_logo(self) -> None:
        p = self.settings.logo_path
        self.f_logo_name.setText(Path(p).name if p else "No logo")
        self.f_logo_name.setToolTip(p)
        self.f_logo_clear.setEnabled(bool(p))

    def _on_edit(self, *_):
        if self._loading:
            return
        self._read()
        self.changed.emit()

    def _read(self) -> None:
        s = self.settings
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
        self.settings = s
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

    def set_image_quality(self, quality_id: str) -> None:
        """Pick a quality choice (used by the Export menu); goes through the normal edit path."""
        i = self.f_quality.findData(quality_id)
        if i >= 0:
            self.f_quality.setCurrentIndex(i)  # triggers _on_edit -> settings + changed

    def set_watermark_on(self, on: bool) -> None:
        if self.f_wm_on.isChecked() != on:
            self.f_wm_on.setChecked(on)  # triggers _on_edit -> changed
