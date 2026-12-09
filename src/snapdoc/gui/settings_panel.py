"""Right panel: the report settings form (title, tester, header/footer, watermark, template...).

The fields live in `ReportForm` (report_form.py); this panel adds the title row, the
collapse button and the scroll area, and re-exports the form's `f_*` fields. It emits
`changed` after every edit. To add a setting, see report_form.py.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QToolButton,
    QVBoxLayout,
)

from snapdoc import APP_NAME
from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.report_form import ReportForm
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
        self.form = ReportForm(templates)  # the cards; also reusable in the Export dialog
        self.form.changed.connect(self.changed)
        self.choose_logo = self.form.choose_logo
        self.clear_logo = self.form.clear_logo
        self.body.setWidget(self.form)
        self.body.setMinimumWidth(MIN_BODY_WIDTH)

    def __getattr__(self, name: str) -> Any:
        """f_title, f_quality, ...: the form's fields, kept on the panel for callers and tests."""
        if name.startswith("f_") and "form" in self.__dict__:
            return getattr(self.form, name)
        raise AttributeError(name)

    @property
    def settings(self) -> ReportSettings:
        return self.form.settings()

    def set_settings(self, s: ReportSettings) -> None:
        """Show these settings; later edits are written into the same object."""
        self.form.set_settings(s)

    def set_image_quality(self, quality_id: str) -> None:
        """Pick a quality choice (used by the Export menu); goes through the normal edit path."""
        i = self.f_quality.findData(quality_id)
        if i >= 0:
            self.f_quality.setCurrentIndex(i)  # triggers _on_edit -> settings + changed

    def set_watermark_on(self, on: bool) -> None:
        if self.f_wm_on.isChecked() != on:
            self.f_wm_on.setChecked(on)  # triggers _on_edit -> changed
