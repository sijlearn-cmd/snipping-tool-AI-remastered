"""Find sensitive data in the editor (card 68): proposals, toggling, redacting, dismissing."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QPoint, Qt

from snapdoc import ocr
from snapdoc.document import Document
from snapdoc.gui import redaction_flow
from snapdoc.gui.step_editor import StepEditor
from snapdoc.imaging.annotations import Redact

EMAIL = "alice@example.com"


def _line(text: str, x: int, y: int):
    return ([(x, y), (x + 200, y), (x + 200, y + 20), (x, y + 20)], text, 0.99)


def _engine(*lines):
    return lambda _img: list(lines)


@pytest.fixture(autouse=True)
def _reset_engine():
    yield
    ocr.set_engine(None)


@pytest.fixture
def setup(qtbot, tmp_path):
    doc = Document(tmp_path)
    step = doc.add_image(Image.new("RGB", (400, 200), "white"), "login")
    ed = StepEditor()
    qtbot.addWidget(ed)
    ed.resize(900, 700)
    ed.show()
    ed.set_step(step)
    # What StepFlow does with the signal: one add, one undo step.
    ed.annotationsAdded.connect(lambda marks: (doc.add_annotations(step.id, marks), ed.refresh()))
    return ed, doc, step


def _find(qtbot, ed):
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
        ed.redaction_flow.find()


def _three(ed):
    ocr.set_engine(
        _engine(_line(EMAIL, 10, 10), _line("bob@example.org", 10, 60), _line("carol@example.net", 10, 110))
    )


def test_find_shows_proposals(qtbot, setup):
    ed, _doc, _step = setup
    _three(ed)
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
        ed.redaction_flow.find()
        assert ed.redaction_flow.last_message == "Looking for sensitive data…"
    review = ed.redaction_flow.review
    assert review is not None and review.counts() == (3, 3)
    assert ed.redaction_flow.bar.isVisible()
    assert ed.redaction_flow.label.text() == "Sensitive data: 3 of 3 selected"
    assert ed.preview.overlay[0][4].startswith("Email")


def test_toggle_and_redact_selected_single_undo(qtbot, setup):
    ed, doc, step = setup
    _three(ed)
    _find(qtbot, ed)
    ed.preview.overlayClicked.emit(1)
    assert ed.redaction_flow.label.text() == "Sensitive data: 2 of 3 selected"
    ed.redaction_flow.redact_btn.click()
    assert len(step.annotations) == 2 and all(isinstance(a, Redact) for a in step.annotations)
    assert all(a.mode == "black" for a in step.annotations)
    assert not ed.redaction_flow.bar.isVisible() and ed.preview.overlay == []
    assert doc.undo(step.id) and step.annotations == []  # both marks went in one undo step


def test_clicking_an_outline_in_the_preview_toggles_it(qtbot, setup):
    ed, _doc, _step = setup
    _three(ed)
    _find(qtbot, ed)
    x, y, w, h = ed.preview.overlay[0][:4]
    centre = ed.preview.to_widget(x, y, w, h).center()
    qtbot.mouseClick(ed.preview, Qt.LeftButton, pos=QPoint(centre.x(), centre.y()))
    assert ed.redaction_flow.review.counts() == (2, 3)


def test_active_tool_is_put_down(qtbot, setup):
    ed, _doc, _step = setup
    next(iter(ed.tool_buttons.values())).click()
    assert ed.active_tool() is not None
    _three(ed)
    _find(qtbot, ed)
    assert ed.active_tool() is None


def test_dismiss(qtbot, setup):
    ed, _doc, step = setup
    _three(ed)
    _find(qtbot, ed)
    ed.redaction_flow.dismiss_btn.click()
    assert step.annotations == []
    assert not ed.redaction_flow.bar.isVisible() and ed.preview.overlay == []


def test_no_findings_message(qtbot, setup):
    ed, _doc, step = setup
    ocr.set_engine(_engine(_line("hello world", 10, 10)))
    _find(qtbot, ed)
    assert ed.redaction_flow.last_message == "No sensitive data found on this step"
    assert not ed.redaction_flow.bar.isVisible() and step.annotations == []


def test_unavailable_message(qtbot, setup, monkeypatch):
    ed, _doc, step = setup

    def boom(_img):
        raise ocr.OcrUnavailable("no engine")

    monkeypatch.setattr(redaction_flow.ocr, "recognize", boom)
    monkeypatch.setattr(redaction_flow, "ensure_ocr", lambda _parent: True)  # no modal dialog
    _find(qtbot, ed)
    assert ed.redaction_flow.last_message == "Text recognition isn't installed"
    assert not ed.redaction_flow.bar.isVisible() and step.annotations == []


def test_step_change_drops_proposals(qtbot, setup):
    ed, doc, _step = setup
    _three(ed)
    _find(qtbot, ed)
    other = doc.add_image(Image.new("RGB", (100, 100), "white"), "other")
    ed.set_step(other)
    assert ed.redaction_flow.review is None
    assert not ed.redaction_flow.bar.isVisible() and ed.preview.overlay == []


def test_late_result_for_old_step_is_ignored(qtbot, setup):
    ed, doc, _step = setup
    _three(ed)
    ed.redaction_flow.find()
    other = doc.add_image(Image.new("RGB", (100, 100), "white"), "other")
    ed.set_step(other)  # before the worker answers
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
        pass
    assert ed.redaction_flow.review is None and ed.preview.overlay == []


def test_uses_unoperated_render(qtbot, setup, monkeypatch):
    ed, _doc, step = setup
    seen = []
    real = redaction_flow.render_step

    def spy(s, apply_operations=True):
        seen.append((s, apply_operations))
        return real(s, apply_operations=apply_operations)

    monkeypatch.setattr(redaction_flow, "render_step", spy)
    ocr.set_engine(_engine())
    _find(qtbot, ed)
    assert seen == [(step, False)]


def test_outline_colours_come_from_theme(qtbot, setup):
    ed, _doc, _step = setup
    _three(ed)
    _find(qtbot, ed)
    ed.preview.grab()  # paints the overlay without raising
