"""The step details panel on the right (card 108)."""

from __future__ import annotations

import json

import pytest
from PIL import Image
from PySide6.QtCore import QMimeData, QSettings, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from snapdoc import session
from snapdoc.export.html_export import export_html
from snapdoc.gui import main_window as mw
from snapdoc.gui import step_details
from snapdoc.gui.step_details import DEFAULT_WIDTH, WIDTH_KEY


@pytest.fixture
def qsettings(tmp_path):
    return QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)


@pytest.fixture(autouse=True)
def _no_message_boxes(monkeypatch):
    for name in ("warning", "critical", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda *a: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.Yes)


def _make_window(qtbot, tmp_path, qsettings):
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    w.resize(1280, 800)
    w.show()
    qtbot.waitExposed(w)
    return w


@pytest.fixture
def window(qtbot, tmp_path, qsettings):
    return _make_window(qtbot, tmp_path, qsettings)


def _add_step(window, caption="Open the page"):
    window.add_image(Image.new("RGB", (1600, 900), (30, 90, 160)), caption)


def test_details_on_right_of_preview(window):
    _add_step(window)
    ed, details = window.editor, window.editor.details
    assert details.parent() is not ed  # the panel is beside the editor, not inside it
    assert details.mapTo(window, details.rect().topLeft()).x() >= ed.mapTo(window, ed.rect().topRight()).x()
    for w in (details.caption, *details.chips.values(), *details.notes.values()):
        assert details.isAncestorOf(w)  # caption, result chips, expected and actual live in the panel
        assert not ed.preview.isAncestorOf(w)
    assert ed.caption is details.caption and ed.notes is details.notes
    assert details.heading_text() == "Step 1 of 1"
    # nothing of the step's details is left above or below the screenshot
    assert not any(ed.isAncestorOf(w) for w in (details.caption, *details.notes.values()))


def test_caption_edit_updates_document(qtbot, window):
    _add_step(window)
    window.editor.details.caption.setPlainText("New caption")
    window.editor.details.caption.textEdited.emit("New caption")
    assert window.doc.steps[0].caption == "New caption"
    assert "New caption" in window.steps_panel.list.item(0).text()


def test_preview_at_least_540_high(qtbot, window):
    _add_step(window)
    qtbot.wait(50)
    assert window.editor.preview.height() >= 540


def test_report_fields_in_panel_saved(window):
    d = window.editor.details
    assert d.isAncestorOf(window.header.f_tester)
    window.header.f_tester.setText("Ann")
    assert window.doc.settings.tester == "Ann"  # the export reads this same settings object
    assert d.edit_report_link is not None


def test_splitter_width_remembered(qtbot, tmp_path, qsettings):
    w = _make_window(qtbot, tmp_path, qsettings)
    w.splitter.setSizes([300, w.width() - 300 - 400, 400])
    w.splitter.splitterMoved.emit(0, 2)
    assert int(qsettings.value(WIDTH_KEY)) == w.editor.details.width()
    saved = w.editor.details.width()
    w2 = _make_window(qtbot, tmp_path, qsettings)
    assert abs(w2.editor.details.width() - saved) <= 2


def test_empty_state(window):
    d = window.editor.details
    assert d.empty_label.isVisibleTo(d) and d.empty_label.text() == "Capture a step to see its details"
    assert not d.caption.isVisibleTo(d)
    assert d.isAncestorOf(window.header) and window.header.isVisibleTo(d)  # Report section stays
    _add_step(window)
    assert not d.empty_label.isVisibleTo(d) and d.caption.isVisibleTo(d)


def test_oversized_saved_width_resets(qtbot, tmp_path, qsettings):
    qsettings.setValue(WIDTH_KEY, 5000)
    w = _make_window(qtbot, tmp_path, qsettings)
    assert abs(w.editor.details.width() - DEFAULT_WIDTH) <= 2
    assert step_details.usable_width(5000, 1280) == DEFAULT_WIDTH
    assert step_details.usable_width(100, 1280) == DEFAULT_WIDTH
    assert step_details.usable_width(400, 1280) == 400


SOURCE = {"kind": "button", "name": "Add to Cart"}


def _add_sourced(window):
    window.step_flow.add_image(Image.new("RGB", (800, 600)), "Click “Add to Cart”", SOURCE)


def test_source_box_shown(window):
    _add_sourced(window)
    d = window.editor.details
    assert d.source_box.isVisibleTo(d)
    assert d.source_label.text() == "Written from your click — button “Add to Cart”"


def test_source_box_hides_on_edit(qtbot, window):
    _add_sourced(window)
    d = window.editor.details
    d.caption.setFocus()
    qtbot.keyClicks(d.caption, "!")
    assert not d.source_box.isVisibleTo(d)


def test_no_source_no_box(window):
    _add_step(window)
    assert not window.editor.details.source_box.isVisibleTo(window.editor.details)


def test_source_box_contrast_dark():
    from snapdoc.colours import contrast_ratio
    from snapdoc.gui.theme import DARK

    assert contrast_ratio(DARK["muted"], DARK["panel"]) >= 4.5  # the box uses the "caption" role (muted)


# --- multi-line Expected / Actual boxes (card 129) ---------------------------------

LOG = "Traceback (most recent call last):\n  File app.py, line 3\nKeyError: 'total'"


def _paste(box, text):
    data = QMimeData()
    data.setText(text)
    box.insertFromMimeData(data)


def test_note_keeps_line_breaks(qtbot, window, tmp_path):
    _add_step(window)
    box = window.editor.notes["actual"]
    _paste(box, LOG)
    assert box.text() == LOG
    assert window.doc.steps[0].extra["actual"] == LOG

    def saved():
        data = json.loads((window.doc.folder / session.SESSION_FILE).read_text())
        assert data["steps"][0]["extra"].get("actual") == LOG

    qtbot.waitUntil(saved, timeout=3000)
    out = tmp_path / "report.html"
    export_html(window.doc.steps, window.doc.settings, str(out))
    page = out.read_text(encoding="utf-8")
    assert "Traceback (most recent call last):<br>" in page and "KeyError" in page


def test_tab_leaves_note(qtbot, window):
    _add_step(window)
    box = window.editor.notes["expected"]
    box.setFocus()
    qtbot.keyClicks(box, "first")
    qtbot.keyClick(box, Qt.Key_Return)
    qtbot.keyClicks(box, "second")
    qtbot.keyClick(box, Qt.Key_Tab)
    assert QApplication.focusWidget() not in (box, None)
    assert box.text() == "first\nsecond"  # no tab character
    assert window.doc.steps[0].extra["expected"] == "first\nsecond"


def test_note_letter_keys_type_text(qtbot, window):
    _add_step(window)
    box = window.editor.notes["expected"]
    box.setFocus()
    qtbot.keyClicks(box, "box")
    qtbot.keyClick(box, Qt.Key_Return)
    qtbot.keyClicks(box, "arrow")
    assert box.text() == "box\narrow"
    assert window.editor.active_tool() is None


def test_note_height_grows_to_limit(qtbot, window):
    _add_step(window)
    box = window.editor.notes["actual"]
    two_lines = box.height()
    line = box.fontMetrics().lineSpacing()
    assert 2 * line <= two_lines < 3 * line + 16
    box.setText("one line")
    assert box.height() == two_lines
    box.setText("1\n2\n3")
    assert box.height() == two_lines + line
    box.setText("\n".join(str(i) for i in range(40)))
    limit = box.height()
    assert limit == two_lines + (step_details.MAX_NOTE_LINES - 2) * line
    qtbot.waitUntil(lambda: box.verticalScrollBar().maximum() > 0)  # past the limit it scrolls
    box.setText("word " * 100)  # one long line wraps and grows too
    qtbot.waitUntil(lambda: box.height() > two_lines)
    box.setText("")
    assert box.height() == two_lines


def test_existing_notes_show_unchanged(window):
    _add_step(window)
    step = window.doc.steps[0]
    step.extra.update(expected="Total is 10", actual=LOG)
    window.editor.set_step(step)
    assert window.editor.notes["expected"].text() == "Total is 10"
    assert window.editor.notes["actual"].text() == LOG
    assert window.editor.notes["actual"].document().blockCount() == 3  # shown line by line
    assert step.extra == {"expected": "Total is 10", "actual": LOG}  # showing a note does not rewrite it
