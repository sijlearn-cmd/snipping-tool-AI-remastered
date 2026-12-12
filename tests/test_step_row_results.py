"""Result buttons on step rows: the wiring from the list to Document and the editor (card 107)."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, Qt

from snapdoc import capture
from snapdoc.gui import main_window as mw
from snapdoc.gui import step_list


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    for i in range(3):
        w.add_image(Image.new("RGB", (80, 50)), f"step {i}")
    return w


def _click(window, qtbot, row, status):
    lst = window.steps_panel.list
    rect = step_list.row_button_rects(lst.visualItemRect(lst.item(row)))[status]
    qtbot.mouseClick(lst.viewport(), Qt.LeftButton, pos=rect.center())


def test_row_fail_updates_document_and_editor(window, qtbot):
    window.steps_panel.list.setCurrentRow(0)
    _click(window, qtbot, 0, "fail")
    assert window.doc.steps[0].extra["status"] == "fail"
    assert window.steps_panel.list.item(0).data(step_list.STATUS_ROLE) == "fail"
    assert window.editor.status_buttons["fail"].isChecked()
    _click(window, qtbot, 0, "fail")  # again: cleared
    assert "status" not in window.doc.steps[0].extra
    assert not window.editor.status_buttons["fail"].isChecked()


def test_row_click_on_other_step_leaves_open_step(window, qtbot):
    window.steps_panel.list.setCurrentRow(0)
    _click(window, qtbot, 2, "pass")
    assert window.doc.steps[2].extra["status"] == "pass"
    assert not window.editor.status_buttons["pass"].isChecked()


def test_reorder_keeps_status(window):
    window.doc.set_status(window.doc.steps[0].id, "fail")
    first = window.doc.steps[0].id
    lst = window.steps_panel.list
    lst.addItem(lst.takeItem(0))  # what a drag does: the first row goes to the end
    window.steps_panel.orderChanged.emit(window.steps_panel.ids())
    assert window.doc.steps[-1].id == first
    assert window.doc.steps[-1].extra["status"] == "fail"
    last_item = lst.item(2)
    assert last_item.data(step_list.STATUS_ROLE) == "fail"


def test_save_error_leaves_row(window, monkeypatch, qtbot):
    window.steps_panel.list.setCurrentRow(0)

    def boom():
        raise OSError("disk full")

    monkeypatch.setattr(window.doc, "save", boom)
    _click(window, qtbot, 0, "pass")
    assert "status" not in window.doc.steps[0].extra
    assert window.steps_panel.list.item(0).data(step_list.STATUS_ROLE) in ("", None)
    assert "Autosave failed" in window.statusBar().currentMessage()
