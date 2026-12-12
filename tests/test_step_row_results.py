"""Card 107: the Pass / Fail / Blocked buttons on a step row reach the Document and the editor."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings

from snapdoc import capture
from snapdoc.gui import main_window as mw


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _add(window, n=3):
    for i in range(n):
        window.add_image(Image.new("RGB", (200, 100)), f"step {i}")


def test_row_fail_updates_document_and_editor(window):
    _add(window, 2)
    panel = window.steps_panel
    sid = window.doc.steps[0].id
    panel.list.setCurrentRow(0)
    panel.row_buttons(sid)["fail"].click()
    assert window.doc.steps[0].extra["status"] == "fail"
    assert panel.row_buttons(sid)["fail"].property("filled") is True
    assert window.editor.status_buttons["fail"].isChecked()
    panel.row_buttons(sid)["fail"].click()  # again: cleared
    assert "status" not in window.doc.steps[0].extra
    assert not window.editor.status_buttons["fail"].isChecked()


def test_row_status_on_other_step_leaves_editor_alone(window):
    _add(window, 2)
    panel = window.steps_panel
    panel.list.setCurrentRow(0)
    panel.row_buttons(window.doc.steps[1].id)["pass"].click()
    assert window.doc.steps[1].extra["status"] == "pass"
    assert not window.editor.status_buttons["pass"].isChecked()


def test_reorder_keeps_status(window):
    _add(window, 3)
    for step, st in zip(window.doc.steps, ("pass", "fail", "blocked"), strict=True):
        window.doc.set_status(step.id, st)
    window.step_flow.refresh()
    ids = [s.id for s in window.doc.steps]
    window.step_flow.on_order_changed([ids[2], ids[0], ids[1]])
    window.step_flow.refresh()
    panel = window.steps_panel
    assert panel.ids() == [ids[2], ids[0], ids[1]]
    want = {ids[0]: "pass", ids[1]: "fail", ids[2]: "blocked"}
    for sid, st in want.items():
        assert window.doc.get(sid).extra["status"] == st
        assert panel.row_buttons(sid)[st].property("filled") is True


def test_save_error_leaves_row(window, monkeypatch):
    _add(window, 1)
    sid = window.doc.steps[0].id

    def boom():
        raise OSError("disk full")

    monkeypatch.setattr(window.doc, "save", boom)
    window.steps_panel.row_buttons(sid)["fail"].click()
    assert "status" not in window.doc.steps[0].extra
    assert window.steps_panel.row_buttons(sid)["fail"].property("filled") is False
    assert "Autosave failed" in window.statusBar().currentMessage()
