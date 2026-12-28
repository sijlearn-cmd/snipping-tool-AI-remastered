"""The quick card: a small always-on-top card after each capture (caption, Pass/Fail, Mark up, Undo)."""

import pytest
from PIL import Image
from PySide6.QtCore import QEvent, QObject, QPointF, QSettings, Qt, Signal
from PySide6.QtGui import QEnterEvent
from PySide6.QtWidgets import QApplication

from snapdoc import capture, recorder, window_info
from snapdoc.document import Document
from snapdoc.geometry import MonitorInfo, Rect
from snapdoc.gui import capture_flow, quick_card
from snapdoc.gui import main_window as mw


@pytest.fixture
def win(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    yield w


def capture_one(win, element=None):
    win.capture_flow.captured.emit(Image.new("RGB", (40, 30), "white"), element)
    return win.quick_card


def test_shows_without_focus(win):
    before = QApplication.activeWindow()
    card = capture_one(win)
    assert card is not None and card.isVisible()
    assert card.windowFlags() & Qt.WindowStaysOnTopHint
    assert card.testAttribute(Qt.WA_ShowWithoutActivating)
    assert QApplication.activeWindow() is before
    step = win.doc.steps[-1]
    assert card.step_id == step.id
    assert card.caption.text() == step.caption
    assert not card.thumb.pixmap().isNull()


def test_caption_and_fail_saved(win, qtbot, monkeypatch):
    saves = []
    monkeypatch.setattr(win, "save_session", lambda: saves.append(1))
    card = capture_one(win)
    qtbot.keyClicks(card.caption, "Login fails")
    card.fail_btn.click()
    step = win.doc.steps[-1]
    assert step.caption == "Login fails"
    assert step.extra["status"] == "fail"
    assert saves
    assert not card.isVisible()


def test_pass_sets_status(win):
    card = capture_one(win)
    card.pass_btn.click()
    assert win.doc.steps[-1].extra["status"] == "pass"
    assert not card.isVisible()


def test_undo_capture_removes_step(win):
    card = capture_one(win)
    card.undo_btn.click()
    assert win.doc.steps == []
    assert not card.isVisible()


def test_mark_up_selects_step(win):
    capture_one(win)
    capture_one(win)
    first = win.doc.steps[0].id
    win.steps_panel.set_steps(win.doc.steps, first)
    card = win.quick_card
    card.markup_btn.click()
    assert win.steps_panel.current_id() == card.step_id == win.doc.steps[-1].id
    assert not card.isVisible()


def test_fades_unless_hovered(win):
    card = capture_one(win)
    card.hovered = True
    card.fade_timer.timeout.emit()
    assert card.isVisible()
    card.hovered = False
    card.fade_timer.timeout.emit()
    assert not card.isVisible()


def test_stays_while_caption_has_focus(win):
    card = capture_one(win)
    card.caption.setFocus()
    card.has_caption_focus = lambda: True
    card.fade_timer.timeout.emit()
    assert card.isVisible()


def test_hover_events_pause_the_timer(win):
    card = capture_one(win)
    card.enterEvent(QEnterEvent(QPointF(), QPointF(), QPointF()))
    assert card.hovered
    card.leaveEvent(QEvent(QEvent.Leave))
    assert not card.hovered and card.fade_timer.isActive()


def test_setting_off_no_card(win):
    win.qs.setValue(quick_card.SETTING_KEY, False)
    assert capture_one(win) is None
    assert len(win.doc.steps) == 1


def test_menu_item_toggles_setting(win):
    item = win.quick_card_item
    assert item.isCheckable() and item.isChecked()
    item.setChecked(False)
    assert win.qs.value(quick_card.SETTING_KEY, True, type=bool) is False


def test_new_capture_replaces_old_card(win):
    first = capture_one(win)
    second = capture_one(win)
    assert second is not first and not first.isVisible()


class FocusFake:
    def __init__(self):
        self.set_calls = []

    def GetForegroundWindow(self):
        return 42

    def SetForegroundWindow(self, handle):
        self.set_calls.append(handle)
        return 1


@pytest.fixture
def fake_user32(monkeypatch):
    fake = FocusFake()
    monkeypatch.setattr(quick_card.QuickCard, "focus_kwargs", {"platform": "win32", "user32": fake})
    return fake


def test_focus_returned_after_click(win, fake_user32):
    card = capture_one(win)
    assert card.previous_window == 42
    card.fail_btn.click()
    assert fake_user32.set_calls == [42]
    assert not card.isVisible()


def test_no_activate_on_fade(win, fake_user32):
    card = capture_one(win)
    card._on_fade()
    assert not card.isVisible()
    assert fake_user32.set_calls == []


def test_nothing_called_on_linux(win):
    card = capture_one(win)
    assert card.previous_window is None
    card.pass_btn.click()
    assert not card.isVisible()


def test_activate_failure_still_closes(win, fake_user32, monkeypatch):
    monkeypatch.setattr(fake_user32, "SetForegroundWindow", lambda h: (_ for _ in ()).throw(OSError()))
    card = capture_one(win)
    card.pass_btn.click()
    assert not card.isVisible()


# ---------- card 117: the card never appears in a screenshot ----------
MODES = ("full", "region", "repeat", "window")


def visible_cards(win):
    return [
        x
        for x in QApplication.topLevelWidgets()
        if isinstance(x, quick_card.QuickCard) and x.w is win and x.isVisible()
    ]


@pytest.fixture
def grabs(win, monkeypatch):
    """Fake every screen grab; each entry is the number of cards visible when the screen was grabbed."""
    seen = []

    def shot(*_args):
        seen.append(len(visible_cards(win)))
        return Image.new("RGB", (40, 30), "white")

    class FakeOverlay(QObject):
        selected = Signal(object, object)
        cancelled = Signal()

        def start(self):
            self.selected.emit(shot(), Rect(0, 0, 40, 30))

    monkeypatch.setattr(capture_flow, "HIDE_DELAY_MS", 0)
    monkeypatch.setattr(capture_flow, "RegionCapture", FakeOverlay)
    monkeypatch.setattr(capture, "grab", shot)
    monkeypatch.setattr(capture, "grab_rect", shot)
    monkeypatch.setattr(window_info, "active_window", lambda: None)
    win.qs.setValue(capture_flow.LAST_REGION_KEY, capture.rect_to_text(Rect(0, 0, 40, 30)))
    return seen


def run_capture(win, qtbot, mode):
    with qtbot.waitSignal(win.capture_flow.captured):
        win.capture_flow.start(mode)


@pytest.mark.parametrize("mode", MODES)
def test_card_hidden_before_grab(win, qtbot, grabs, mode):
    capture_one(win)
    assert len(visible_cards(win)) == 1
    run_capture(win, qtbot, mode)
    assert grabs == [0]


def test_new_card_after_second_capture(win, qtbot, grabs):
    first = capture_one(win).step_id
    run_capture(win, qtbot, "full")
    assert grabs == [0]
    assert visible_cards(win) == [win.quick_card]
    assert win.quick_card.step_id == win.doc.steps[-1].id != first


def test_card_closes_when_recording_starts(win, monkeypatch):
    class FakeClicks:
        def start(self, on_click):
            pass

        def stop(self):
            pass

    monkeypatch.setattr(recorder, "is_supported", lambda: True)
    monkeypatch.setattr(win.recorder_flow, "source", FakeClicks())
    capture_one(win)
    win.recorder_flow.start()
    assert win.recorder_flow.recording
    assert visible_cards(win) == []
    win.recorder_flow.stop()


@pytest.mark.parametrize("refusal", ("busy", "blocked"))
def test_refused_capture_keeps_card(win, monkeypatch, refusal):
    card = capture_one(win)
    if refusal == "busy":
        win.capture_flow.busy = True
    else:

        def blocked(*_a, **_k):
            raise capture.CaptureError("blocked")

        monkeypatch.setattr(capture, "check_supported", blocked)
        monkeypatch.setattr(capture_flow.QMessageBox, "warning", lambda *a, **k: None)
    win.capture_flow.start("full")
    assert visible_cards(win) == [card]


def test_card_hidden_in_mini_mode(win, qtbot, grabs):
    win.enter_mini()
    capture_one(win)
    run_capture(win, qtbot, "full")
    assert grabs == [0]
    qtbot.waitUntil(win.mini_bar.isVisible)
    assert not win.isVisible()
    assert visible_cards(win) == [win.quick_card]
    win.leave_mini()


# ---------- card 118: the card never loses a caption ----------
def type_on_card(qtbot, card, text):
    """Replace the card's caption the way a tester does (setText would not emit textEdited)."""
    card.caption.selectAll()
    qtbot.keyClicks(card.caption, text)


@pytest.mark.parametrize("button, status", (("pass_btn", "pass"), ("fail_btn", "fail"), ("markup_btn", None)))
def test_untouched_card_keeps_window_caption(win, button, status):
    card = capture_one(win)
    win.step_flow.on_caption_edited("Typed in the window")
    getattr(card, button).click()
    step = win.doc.steps[-1]
    assert step.caption == "Typed in the window"
    assert step.extra.get("status") == status


def test_card_text_saved_on_next_capture(win, qtbot, grabs):
    card = capture_one(win)
    type_on_card(qtbot, card, "First step")
    run_capture(win, qtbot, "full")
    assert [s.caption for s in win.doc.steps] == ["First step", ""]


def test_card_text_saved_on_timeout(win, qtbot):
    card = capture_one(win)
    type_on_card(qtbot, card, "Slow typist")
    card._on_fade()
    assert not card.isVisible()
    assert Document.open(win.doc.folder).steps[-1].caption == "Slow typist"


def test_clearing_caption_on_card(win, qtbot):
    win.capture_flow.captured.emit(Image.new("RGB", (40, 30), "white"), None)
    win.step_flow.on_caption_edited("Unwanted")
    quick_card.close_open(win)
    card = quick_card.QuickCard(win, win.doc.steps[-1].id)
    qtbot.addWidget(card)
    card.caption.selectAll()
    qtbot.keyClick(card.caption, Qt.Key_Backspace)
    qtbot.keyClick(card.caption, Qt.Key_Return)
    assert win.doc.steps[-1].caption == ""


def test_undo_saves_nothing(win, qtbot):
    capture_one(win)
    card = capture_one(win)
    type_on_card(qtbot, card, "Thrown away")
    card.undo_btn.click()
    assert [s.caption for s in win.doc.steps] == [""]


def test_close_after_step_deleted(win, qtbot):
    card = capture_one(win)
    type_on_card(qtbot, card, "Gone")
    win.step_flow.delete_steps([card.step_id])
    card.close()
    assert not card.isVisible()
    assert win.doc.steps == []


def test_card_text_saved_when_app_closes(win, qtbot):
    card = capture_one(win)
    type_on_card(qtbot, card, "Before quitting")
    win.close()
    assert not card.isVisible()
    assert Document.open(win.doc.folder).steps[-1].caption == "Before quitting"


def test_later_window_caption_wins(win, qtbot):
    card = capture_one(win)
    type_on_card(qtbot, card, "Older card text")
    win.step_flow.on_caption_edited("Newer window text")
    card.close()
    assert win.doc.steps[-1].caption == "Newer window text"
