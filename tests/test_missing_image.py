"""A screenshot file deleted while SnapDoc is open shows a message, never an error (card 125)."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog, QMessageBox

from snapdoc import ocr
from snapdoc.gui import main_window as mw
from snapdoc.imaging.annotations import Redact


@pytest.fixture
def messages(monkeypatch):
    """Record message boxes instead of opening them (a modal box would hang the run)."""
    seen: list[str] = []
    for name in ("warning", "critical", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda *a, **k: seen.append(a[2]))
    return seen


@pytest.fixture
def window(qtbot, tmp_path, messages):
    qs = QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _two_steps_first_missing(w):
    """Two steps, the first one selected, its PNG then deleted behind SnapDoc's back."""
    w.add_image(Image.new("RGB", (2000, 1000), "white"), caption="gone")
    w.add_image(Image.new("RGB", (2000, 1000), "white"), caption="kept")
    gone, kept = w.doc.steps
    w.steps_panel.list.setCurrentRow(1)
    Path(gone.image_path).unlink()
    w.steps_panel.list.setCurrentRow(0)
    return gone, kept


def test_select_missing_file(qtbot, window):
    gone, _ = _two_steps_first_missing(window)
    editor = window.editor
    assert editor.missing_label.isVisible()
    assert "missing" in editor.missing_label.text()
    assert Path(gone.image_path).name in editor.missing_label.text()
    assert not editor.preview.isVisible()
    qtbot.wait(20)  # the redaction flow re-enables its button on the next event-loop turn
    assert not editor.markup_bar.find_btn.isEnabled()
    assert not any(b.isEnabled() for b in editor.tool_buttons.values())

    editor.caption.setText("")
    qtbot.keyClicks(editor.caption, "new caption")
    qtbot.keyClicks(editor.notes["expected"], "it works")
    assert gone.caption == "new caption"
    assert gone.extra["expected"] == "it works"

    window.steps_panel.list.setCurrentRow(1)  # an intact step shows its screenshot again
    assert editor.preview.isVisible() and not editor.missing_label.isVisible()
    assert editor.markup_bar.isEnabled()


@pytest.mark.parametrize("action", ["copy_image", "copy_text", "auto_fit", "duplicate"])
def test_actions_on_missing_file(monkeypatch, window, messages, action):
    monkeypatch.setattr(ocr, "available", lambda: True)  # no setup dialog (it would hang)
    gone, kept = _two_steps_first_missing(window)
    flow = window.step_flow
    {
        "copy_image": flow.copy_image,
        "copy_text": flow.copy_text,
        "auto_fit": lambda: flow.auto_fit_width(800),
        "duplicate": flow.duplicate_selected,
    }[action]()
    assert len(messages) == 1
    assert "missing" in messages[0] and Path(gone.image_path).name in messages[0]
    assert len(window.doc.steps) == 2
    if action == "auto_fit":  # the other steps are still fitted
        assert kept.operations and not gone.operations


def test_replace_repairs_missing_file(monkeypatch, tmp_path, window, messages):
    gone, _ = _two_steps_first_missing(window)
    new = tmp_path / "new.png"
    Image.new("RGB", (640, 480), "red").save(new)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(new), ""))
    window.step_flow.replace_selected_image()
    assert messages == []  # no marks, nothing to check
    assert Path(gone.image_path).exists() and gone.caption == "gone"
    assert window.editor.preview.isVisible() and not window.editor.missing_label.isVisible()


def test_replace_missing_file_with_marks_warns(monkeypatch, tmp_path, window, messages):
    gone, _ = _two_steps_first_missing(window)
    window.doc.add_annotation(gone.id, Redact(5, 5, 20, 20))
    new = tmp_path / "new.png"
    Image.new("RGB", (640, 480), "red").save(new)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(new), ""))
    window.step_flow.replace_selected_image()
    assert len(messages) == 1
    assert "Check the marks and redaction boxes" in messages[0]
    assert gone.annotations == [Redact(5, 5, 20, 20)]
