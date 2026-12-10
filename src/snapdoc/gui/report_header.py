"""The thin strip above the screenshot: Test case ID, Tester and Environment in one row (card 82).

It is a `ReportForm(sections={"header"})` whose three fields are moved into a single row. The other
report options (title, layout, watermark...) live in the Export dialog. `changed` fires after each
edit; edits are written into the settings object given to `set_settings`.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.report_form import ReportForm
from snapdoc.model import ReportSettings


class ReportHeader(QWidget):
    changed = Signal()

    def __init__(self, templates: dict[str, ReportTemplate], parent: QWidget | None = None):
        super().__init__(parent)
        # The form owns the fields and the read/write logic; it stays hidden and only the three
        # header fields are shown, moved into the row below.
        self.form = ReportForm(templates, sections={"header"}, parent=self)
        self.form.hide()
        self.f_case = self.form.f_case
        self.f_tester = self.form.f_tester
        self.f_env = self.form.f_env
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 4, 8, 4)
        for label, field in (
            ("Test case ID", self.f_case),
            ("Tester", self.f_tester),
            ("Environment", self.f_env),
        ):
            row.addWidget(QLabel(label))
            row.addWidget(field, 1)
        self.form.changed.connect(self.changed)

    def settings(self) -> ReportSettings:
        return self.form.settings()

    def set_settings(self, s: ReportSettings) -> None:
        """Show these settings; later edits are written into the same object."""
        self.form.set_settings(s)
