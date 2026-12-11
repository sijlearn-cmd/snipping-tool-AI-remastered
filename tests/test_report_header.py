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


def _fields(h):
    return [h.f_case, h.f_tester, h.f_env]


def test_fields_capped_on_wide_window(header):
    header.resize(1920, 60)
    header.layout().activate()
    case, tester, env = _fields(header)
    assert case.width() <= 180 and tester.width() <= 240 and env.width() <= 240
    # they sit together on the left: the last field ends well before the right edge
    assert env.geometry().right() < header.width() // 2


def test_fields_visible_on_narrow_window(header):
    header.resize(1024, 60)
    header.layout().activate()
    for field in _fields(header):
        assert field.width() >= 120
        assert field.geometry().right() <= header.width()
    from PySide6.QtWidgets import QLabel

    for label in header.findChildren(QLabel):
        if label.isVisibleTo(header) and label.text():
            assert label.geometry().right() <= header.width()


def test_long_value_tooltip(header):
    long_id = "TC-" + "9" * 80
    header.f_case.setText(long_id)
    assert header.f_case.text() == long_id  # stored data is not truncated
    assert header.f_case.toolTip() == long_id
    header.f_case.setText("")
    assert header.f_case.toolTip() == ""
