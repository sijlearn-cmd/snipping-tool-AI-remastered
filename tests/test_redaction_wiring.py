"""Card 73: the all-steps sensitive-data search is wired to the document and the step list."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings

from snapdoc import capture, ocr
from snapdoc.gui import main_window as mw
from snapdoc.imaging.annotations import Redact

EMAIL = "alice@example.com"


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


@pytest.fixture(autouse=True)
def _reset_engine():
    ocr.set_engine(None)
    yield
    ocr.set_engine(None)


def _line(text, x, y):
    return ([(x, y), (x + 200, y), (x + 200, y + 20), (x, y + 20)], text, 0.99)


def _three_steps(window):
    steps = [window.doc.add_image(Image.new("RGB", (400, 200), "white")) for _ in range(3)]
    window.step_flow.refresh(steps[0].id)
    # The fake engine sees steps in order: an email on steps 1 and 3, none on step 2.
    answers = iter([[_line(EMAIL, 10, 10)], [], [_line(EMAIL, 10, 10)]])
    ocr.set_engine(lambda _img: next(answers))
    return steps


def _find_all(qtbot, window):
    flow = window.editor.redaction_flow
    with qtbot.waitSignal(flow.finished, timeout=5000):
        flow.find_all()
    return flow


def test_window_sets_steps_provider_and_goto(window):
    flow = window.editor.redaction_flow
    assert flow.steps_provider is not None and flow.goto_step is not None


def test_find_all_checks_every_step(qtbot, window):
    _three_steps(window)
    flow = _find_all(qtbot, window)
    assert flow.label.text() == "Sensitive data: 2 found on 2 of 3 steps"


def test_next_step_selects_step_in_list(qtbot, window):
    steps = _three_steps(window)
    flow = _find_all(qtbot, window)
    assert window.steps_panel.current_id() == steps[0].id
    flow.next_step()
    assert window.steps_panel.current_id() == steps[2].id
    assert window.editor.step.id == steps[2].id
    assert flow.review is not None and flow.review.proposals


def test_redact_all_one_undo_per_step(qtbot, window):
    steps = _three_steps(window)
    flow = _find_all(qtbot, window)
    flow.redact_all()
    assert [len(s.annotations) for s in steps] == [1, 0, 1]
    assert isinstance(steps[0].annotations[0], Redact)
    assert window.doc.undo(steps[0].id)
    assert steps[0].annotations == []
    assert len(steps[2].annotations) == 1


def test_redact_all_saves_once(qtbot, window, monkeypatch):
    _three_steps(window)
    flow = _find_all(qtbot, window)
    calls = []
    monkeypatch.setattr(window, "save_session", lambda *a, **k: calls.append(1))
    flow.redact_all()
    assert calls == [1]


def test_deleted_step_in_batch_is_skipped(qtbot, window):
    from snapdoc.gui import redaction_wiring

    steps = _three_steps(window)
    marks = [Redact(x=1, y=1, w=10, h=10)]
    batch = [("gone", marks), (steps[1].id, list(marks))]
    redaction_wiring.on_all_redactions(window, batch)
    assert steps[1].annotations and not steps[0].annotations
