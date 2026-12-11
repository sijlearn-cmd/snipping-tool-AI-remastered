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
    asked = []
    monkeypatch.setattr(redaction_flow, "offer_repair", lambda parent: asked.append(parent) or False)
    _find(qtbot, ed)
    assert len(asked) == 1  # the shared repair helper is offered once (card 104)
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


# ---------- card 71: all steps ----------
def _all_setup(qtbot, tmp_path, n=5):
    doc = Document(tmp_path)
    steps = [doc.add_image(Image.new("RGB", (400, 200), "white"), f"s{i}") for i in range(n)]
    ed = StepEditor()
    qtbot.addWidget(ed)
    ed.resize(900, 700)
    ed.show()
    ed.set_step(steps[0])
    flow = ed.redaction_flow
    flow.steps_provider = lambda: list(doc.steps)
    flow.goto_step = lambda sid: ed.set_step(doc.get(sid))
    batches = []
    flow.allRedactionsAccepted.connect(
        lambda batch: (batches.append(batch), [doc.add_annotations(sid, marks) for sid, marks in batch])
    )
    return ed, doc, steps, flow, batches


def _find_all(qtbot, flow):
    with qtbot.waitSignal(flow.finished, timeout=10000):
        flow.find_all()


def _by_call(*per_call):
    """An engine whose n-th call answers per_call[n] (steps are read one after another)."""
    calls = iter(per_call)
    return lambda _img: list(next(calls, ()))


def test_all_steps_progress_and_summary(qtbot, tmp_path):
    ed, _doc, steps, flow, _b = _all_setup(qtbot, tmp_path)
    seen = []
    flow.progress.connect(lambda i, n: seen.append((i, n)))
    ocr.set_engine(
        _by_call(
            [_line(EMAIL, 10, 10), _line("bob@example.org", 10, 60)],
            [],
            [_line("carol@example.net", 10, 10), _line("dan@example.net", 10, 60)],
            [],
            [],
        )
    )
    _find_all(qtbot, flow)
    assert seen == [(1, 5), (2, 5), (3, 5), (4, 5), (5, 5)]
    assert flow.label.text() == "Sensitive data: 4 found on 2 of 5 steps"
    assert flow.redact_all_btn.isVisible() and flow.next_btn.isVisible() and flow.dismiss_btn.isVisible()
    assert not flow.cancel_btn.isVisible()
    qtbot.waitUntil(lambda: len(ed.preview.overlay) == 2)
    assert ed.step is steps[0]


def test_step_change_keeps_all_steps_review(qtbot, tmp_path):
    ed, _doc, steps, flow, _b = _all_setup(qtbot, tmp_path)
    ocr.set_engine(_by_call([_line(EMAIL, 10, 10)], [], [_line("carol@example.net", 10, 10)], [], []))
    _find_all(qtbot, flow)
    ed.set_step(steps[2])
    qtbot.waitUntil(lambda: flow.review is not None and flow.review.step_id == steps[2].id)
    assert flow.bar.isVisible() and len(ed.preview.overlay) == 1
    ed.preview.overlayClicked.emit(0)  # toggle on step 3
    ed.set_step(steps[1])  # no findings here
    qtbot.waitUntil(lambda: flow.review is None)
    assert flow.bar.isVisible() and ed.preview.overlay == []
    flow.next_btn.click()  # next step with findings after step 2 is step 3
    qtbot.waitUntil(lambda: flow.review is not None and flow.review.step_id == steps[2].id)
    assert flow.review.counts() == (0, 1)  # the toggle was kept
    assert flow.label.text() == "Sensitive data: 2 found on 2 of 5 steps"


def test_redact_all_selected_one_undo_per_step(qtbot, tmp_path):
    ed, doc, steps, flow, batches = _all_setup(qtbot, tmp_path)
    ocr.set_engine(
        _by_call(
            [_line(EMAIL, 10, 10), _line("bob@example.org", 10, 60)],
            [],
            [_line("carol@example.net", 10, 10)],
            [],
            [],
        )
    )
    _find_all(qtbot, flow)
    ed.preview.overlayClicked.emit(1)  # deselect bob on step 1
    flow.redact_all_btn.click()
    assert len(batches) == 1  # one signal, so the owner autosaves once
    assert [sid for sid, _m in batches[0]] == [steps[0].id, steps[2].id]
    assert len(steps[0].annotations) == 1 and len(steps[2].annotations) == 1
    assert all(
        isinstance(a, Redact) and a.mode == "black" for s in (steps[0], steps[2]) for a in s.annotations
    )
    assert not flow.bar.isVisible() and flow.review is None
    assert doc.undo(steps[0].id) and steps[0].annotations == []  # one undo step per step
    assert doc.undo(steps[2].id) and steps[2].annotations == []


def test_same_value_on_three_steps(qtbot, tmp_path):
    ed, _doc, steps, flow, batches = _all_setup(qtbot, tmp_path, n=4)
    ocr.set_engine(
        _by_call(
            [_line("Alice@Example.com", 10, 10)],
            [_line("alice@example.com", 20, 40)],
            [],
            [_line("ALICE@EXAMPLE.COM", 5, 5)],
        )
    )
    _find_all(qtbot, flow)
    assert flow.label.text() == "Sensitive data: 3 found on 3 of 4 steps"
    flow.redact_all_btn.click()
    assert [sid for sid, _m in batches[0]] == [steps[0].id, steps[1].id, steps[3].id]


def test_cancel_keeps_checked_steps(qtbot, tmp_path):
    ed, _doc, steps, flow, batches = _all_setup(qtbot, tmp_path, n=3)
    ocr.set_engine(
        _by_call([_line(EMAIL, 10, 10)], [_line("bob@example.org", 10, 10)], [_line("c@example.net", 1, 1)])
    )
    flow.progress.connect(lambda i, _n: flow.cancel_btn.click() if i == 2 else None)  # while step 2 is read
    _find_all(qtbot, flow)
    assert flow.label.text() == "Sensitive data: 1 found on 1 of 3 steps"
    assert not flow.cancel_btn.isVisible()
    flow.redact_all_btn.click()
    assert [sid for sid, _m in batches[0]] == [steps[0].id]


# ---------- the Find sensitive data button on the mark-up row (card 102) ----------
TIP = "Find sensitive data (Ctrl+Shift+D): look for emails, phone and card numbers, keys"


def _wait_enabled(qtbot, ed, enabled: bool):
    # The flow re-checks the button just after the editor's step changes (a zero-delay timer).
    qtbot.waitUntil(lambda: ed.markup_bar.find_btn.isEnabled() is enabled, timeout=2000)


def test_shield_button_starts_find(qtbot, setup):
    ed, _doc, _step = setup
    bar = ed.markup_bar
    layout = bar.layout()
    names = [layout.itemAt(i).widget() for i in range(layout.count()) if layout.itemAt(i).widget()]
    assert names.index(bar.find_btn) == names.index(bar.tool_buttons["redact"]) + 1  # right after Redact
    assert bar.find_btn.toolTip() == TIP
    assert not bar.find_btn.isCheckable() and not bar.find_btn.icon().isNull()
    assert ed.preview.tool is None  # a command, not a tool
    _three(ed)
    _wait_enabled(qtbot, ed, True)
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
        bar.find_btn.click()
    assert ed.redaction_flow.review is not None and ed.redaction_flow.review.counts() == (3, 3)
    assert ed.preview.tool is None and not bar.find_btn.isChecked()
    assert ed.redaction_flow.action.text() == "Find sensitive data"  # the ⋯ item stays


def test_menu_all_steps(qtbot, tmp_path):
    ed, doc, steps, flow, _batches = _all_setup(qtbot, tmp_path, 3)
    ocr.set_engine(_by_call([_line(EMAIL, 10, 10)], [], [_line("bob@example.org", 10, 10)]))
    menu = ed.markup_bar.find_btn.menu()
    assert [a.text() for a in menu.actions()] == ["On this step", "On all steps"]
    _wait_enabled(qtbot, ed, True)
    with qtbot.waitSignal(flow.finished, timeout=10000):
        menu.actions()[1].trigger()
    assert flow._all is not None and set(flow._all) == {steps[0].id, steps[2].id}
    assert "found on 2 of 3 steps" in flow.label.text()


def test_button_disabled_while_searching(qtbot, setup):
    import threading

    ed, _doc, _step = setup
    gate = threading.Event()

    def slow(_img):
        gate.wait(5)
        return [_line(EMAIL, 10, 10)]

    ocr.set_engine(slow)
    _wait_enabled(qtbot, ed, True)
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=8000):
        ed.markup_bar.find_btn.click()
        assert not ed.markup_bar.find_btn.isEnabled()
        gate.set()
    assert ed.markup_bar.find_btn.isEnabled()
    ed.set_step(None)  # no step selected
    _wait_enabled(qtbot, ed, False)


def test_shortcut_ctrl_shift_d(qtbot, setup):
    from PySide6.QtTest import QTest

    ed, _doc, _step = setup
    _three(ed)
    _wait_enabled(qtbot, ed, True)
    mods = Qt.ControlModifier | Qt.ShiftModifier
    for target in (ed.preview, ed.caption):  # the editor, then the caption box
        target.setFocus()
        ed.redaction_flow.clear()
        with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
            QTest.keyClick(target, Qt.Key_D, mods)
        assert ed.redaction_flow.review is not None
    assert ed.caption.text() == "login"  # the keystroke did not type a "D"


def test_missing_ocr_opens_setup(qtbot, setup, monkeypatch):
    ed, _doc, _step = setup
    monkeypatch.setattr(redaction_flow.ocr, "available", lambda: False)
    opened = []
    monkeypatch.setattr(redaction_flow, "ensure_ocr", lambda parent: opened.append(parent) or False)
    _wait_enabled(qtbot, ed, True)
    with qtbot.waitSignal(ed.redaction_flow.finished, timeout=5000):
        ed.markup_bar.find_btn.click()
    assert opened == [ed]  # the card-94 setup dialog, not just a status message
    assert ed.redaction_flow.last_message == "Text recognition isn't installed"


def test_shield_icon_draws():
    from snapdoc.gui import icons

    assert not icons.icon("shield", "#000000").isNull()
