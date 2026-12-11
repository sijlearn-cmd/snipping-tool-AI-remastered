"""ExportDialog: format list, report form and page sketch (card 80). No file dialogs are opened."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QDialog

from snapdoc.export import templates
from snapdoc.gui.export_dialog import ExportDialog
from snapdoc.model import ReportSettings


@pytest.fixture
def dlg(qtbot):
    d = ExportDialog(ReportSettings(), templates.available(None), "docx")
    qtbot.addWidget(d)
    return d


def _kinds(d):
    return [b.kind for b in d.sketch_widget.boxes]


def test_sketch_repaints_on_change(dlg):
    assert "watermark" not in _kinds(dlg)
    dlg.form.f_wm_on.setChecked(True)
    assert "watermark" in _kinds(dlg)
    before = dlg.sketch_widget.template.orientation
    dlg.form.f_template.setCurrentIndex(dlg.form.f_template.findData("landscape"))
    assert before == "portrait" and dlg.sketch_widget.template.orientation == "landscape"


def test_result_kind_and_settings(dlg):
    dlg.form.f_title.setText("My report")  # header section is hidden, but its field still edits
    dlg.form.f_footer.setText("Secret")
    dlg.accept()
    kind, s = dlg.choice()
    assert kind == "docx" and s.footer_text == "Secret"


def test_choose_other_format(dlg):
    dlg.select_kind("pdf")
    dlg.accept()
    assert dlg.choice()[0] == "pdf"


def test_cancel(dlg):
    dlg.form.f_footer.setText("changed")
    dlg.reject()
    assert dlg.choice() is None
    assert dlg.result() == QDialog.Rejected


def test_does_not_edit_callers_settings(qtbot):
    mine = ReportSettings()
    d = ExportDialog(mine, templates.available(None), "docx")
    qtbot.addWidget(d)
    d.form.f_footer.setText("x")
    assert mine.footer_text == ""


def test_text_formats_disable_layout(dlg):
    layout = (dlg.form.f_per_page, dlg.form.f_cover, dlg.form.f_wm_on, dlg.form.f_quality)
    assert all(w.isEnabled() for w in layout)
    for kind in ("md", "json"):
        dlg.select_kind(kind)
        for w in layout:
            assert not w.isEnabled()
            assert "Word, PDF and HTML" in w.toolTip()
    dlg.select_kind("html")
    assert all(w.isEnabled() for w in layout)


# --- card 92: the dialog fits its controls ---------------------------------------------------


def _qs(tmp_path):
    from PySide6.QtCore import QSettings

    return QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)


def _make(qtbot, qs):
    d = ExportDialog(ReportSettings(), templates.available(None), "docx", qs=qs)
    qtbot.addWidget(d)
    return d


def test_no_horizontal_scroll_at_default_size(qtbot, tmp_path):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QComboBox, QScrollArea

    d = _make(qtbot, _qs(tmp_path))
    d.show()
    qtbot.waitExposed(d)
    scroll = d.findChild(QScrollArea)
    assert scroll.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff
    assert not scroll.horizontalScrollBar().isVisible()
    view = scroll.viewport().rect()
    for combo in d.form.findChildren(QComboBox):
        r = combo.rect()
        top_left = combo.mapTo(scroll.viewport(), r.topLeft())
        bottom_right = combo.mapTo(scroll.viewport(), r.bottomRight())
        assert view.left() <= top_left.x() and bottom_right.x() <= view.right()


def test_size_remembered(qtbot, tmp_path):
    qs = _qs(tmp_path)
    d = _make(qtbot, qs)
    d.resize(720, 560)
    d.accept()
    d2 = _make(qtbot, qs)
    assert (d2.width(), d2.height()) == (720, 560)


def test_size_clamped_to_screen(qtbot, tmp_path):
    from PySide6.QtGui import QGuiApplication

    qs = _qs(tmp_path)
    qs.setValue("export/dialog_size", [99999, 99999])
    d = _make(qtbot, qs)
    avail = QGuiApplication.primaryScreen().availableGeometry()
    assert d.width() <= avail.width() and d.height() <= avail.height()


def test_format_items_have_icons(dlg):
    assert dlg.formats.count() == 5
    for i in range(dlg.formats.count()):
        assert not dlg.formats.item(i).icon().isNull()
    assert dlg.formats.item(0).sizeHint().height() == 32
