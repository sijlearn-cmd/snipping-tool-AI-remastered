"""The thin strip above the screenshot: Test case ID, Tester and Environment in one row (card 82).

It is a `ReportForm(sections={"header"})` whose three fields are moved into a single row. The other
report options (title, layout, watermark...) live in the Export dialog. `changed` fires after each
edit; edits are written into the settings object given to `set_settings`.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QWidget

from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.report_form import ReportForm
from snapdoc.gui.theme import SPACING
from snapdoc.model import ReportSettings

# (label, field name, min px, max px): sized to the expected content, not stretched edge to edge.
FIELD_WIDTHS = {"f_case": (120, 180), "f_tester": (120, 240), "f_env": (120, 240)}


def _show_full_value(field: QLineEdit) -> None:
    """A long value scrolls inside the field; the tooltip shows all of it."""
    field.setToolTip(field.text())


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
        row.setContentsMargins(SPACING["s"], SPACING["xs"], SPACING["s"], SPACING["xs"])
        row.setSpacing(SPACING["xs"])  # label to its field
        for i, (label, name) in enumerate(
            (("Test case ID", "f_case"), ("Tester", "f_tester"), ("Environment", "f_env"))
        ):
            field: QLineEdit = getattr(self, name)
            low, high = FIELD_WIDTHS[name]
            field.setMinimumWidth(low)
            field.setMaximumWidth(high)
            field.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            field.textChanged.connect(lambda _text, f=field: _show_full_value(f))
            _show_full_value(field)
            if i:
                row.addSpacing(SPACING["l"] - SPACING["xs"])  # 16 px between field groups
            row.addWidget(QLabel(label))
            row.addWidget(field, 1)
        row.addStretch(1)  # spare room goes here, so the fields stay together on the left
        self.form.changed.connect(self.changed)

    def settings(self) -> ReportSettings:
        return self.form.settings()

    def set_settings(self, s: ReportSettings) -> None:
        """Show these settings; later edits are written into the same object."""
        self.form.set_settings(s)
