"""ReportHeader: the thin strip with Test case ID, Tester and Environment (card 82)."""

from __future__ import annotations

import pytest

from snapdoc.export import templates
from snapdoc.gui.report_header import ReportHeader
from snapdoc.model import ReportSettings


@pytest.fixture
def header(qtbot):
    h = ReportHeader(templates.available(None))
    qtbot.addWidget(h)
    h.show()
    h.set_settings(ReportSettings())
    return h


def test_three_fields_only(header):
    from PySide6.QtWidgets import QLineEdit

    shown = [w for w in header.findChildren(QLineEdit) if w.isVisibleTo(header)]
    assert shown == [header.f_case, header.f_tester, header.f_env]
    assert not header.form.isVisible()


def test_edit_saves(header, qtbot):
    s = ReportSettings(title="keep", description="d", cover_page=True)
    header.set_settings(s)
    with qtbot.waitSignal(header.changed):
        header.f_tester.setText("Ann")
    header.f_case.setText("TC-1")
    header.f_env.setText("Chrome")
    assert (s.tester, s.test_case_id, s.environment) == ("Ann", "TC-1", "Chrome")
    assert (s.title, s.description, s.cover_page) == ("keep", "d", True)  # other settings untouched


def test_title_is_in_export_dialog_not_strip(header, qtbot):
    from snapdoc.gui.export_dialog import ExportDialog

    dlg = ExportDialog(ReportSettings(title="T"), templates.available(None))
    qtbot.addWidget(dlg)
    dlg.show()
    assert dlg.form.f_title.isVisibleTo(dlg) and dlg.form.f_title.text() == "T"
    assert not header.form.f_title.isVisibleTo(header)
