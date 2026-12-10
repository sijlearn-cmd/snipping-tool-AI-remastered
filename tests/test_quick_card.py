"""The quick card: a small always-on-top card after each capture (caption, Pass/Fail, Mark up, Undo)."""

import pytest
from PIL import Image
from PySide6.QtCore import QEvent, QPointF, QSettings, Qt
from PySide6.QtGui import QEnterEvent
from PySide6.QtWidgets import QApplication

from snapdoc import capture
from snapdoc.geometry import MonitorInfo
from snapdoc.gui import main_window as mw
from snapdoc.gui import quick_card


@pytest.fixture
def win(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    yield w


def capture_one(win, title="Login page - Chrome"):
    win.capture_flow.captured.emit(Image.new("RGB", (40, 30), "white"), title)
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


def test_caption_and_fail_saved(win, monkeypatch):
    saves = []
    monkeypatch.setattr(win, "save_session", lambda: saves.append(1))
    card = capture_one(win)
    card.caption.setText("Login fails")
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
