"""Result buttons on step rows: the wiring from the list to Document and the editor (card 107)."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QRect, QSettings, Qt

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


def _assert_buttons_visible(window, qtbot):
    """Every row's three buttons lie inside the list's viewport, keep 24 px and show their label."""
    lst = window.steps_panel.list
    for i in range(12):  # enough rows for a vertical scroll bar, which takes width from them
        window.add_image(Image.new("RGB", (80, 50)), f"more {i}")
    qtbot.waitUntil(lst.verticalScrollBar().isVisible)
    for row in range(lst.count()):
        rects = step_list.row_button_rects(lst.visualItemRect(lst.item(row)))
        for status, label, _w in step_list.RESULT_BUTTONS:
            rect = rects[status]
            assert rect.left() >= 0 and rect.right() < lst.viewport().width(), status
            assert rect.width() >= 24, status  # WCAG 2.2 SC 2.5.8
            assert rect.width() >= lst.fontMetrics().horizontalAdvance(label), status
        assert not rects["pass"].intersects(rects["fail"])
        assert not rects["fail"].intersects(rects["blocked"])


def test_buttons_inside_row_in_1024_window(window, qtbot):
    window.setFixedSize(1024, 800)  # fixed: font differences can raise the minimum above 1024
    _assert_buttons_visible(window, qtbot)


def test_buttons_inside_row_at_minimum_width(window, qtbot):
    window.splitter.setSizes([1, 2000, 300])  # drag the list as narrow as it goes
    assert window.steps_panel.width() == window.steps_panel.minimumSizeHint().width()
    _assert_buttons_visible(window, qtbot)


def test_wide_row_buttons_unchanged():
    for width in (274, 500):  # 274 is the narrowest row that holds the full-size buttons
        rects = step_list.row_button_rects(QRect(3, 3, width, step_list.ROW_HEIGHT))
        assert rects == {
            "pass": QRect(113, 75, 64, 28),
            "fail": QRect(183, 75, 56, 28),
            "blocked": QRect(245, 75, 32, 28),
        }
