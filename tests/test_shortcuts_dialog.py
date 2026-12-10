"""ShortcutsDialog (card 78): presets, clash blocking, warnings, refused keys. exec() is never called."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMainWindow

from snapdoc import hotkeys
from snapdoc.gui.capture_flow import CaptureFlow
from snapdoc.gui.recorder_flow import RecorderFlow
from snapdoc.gui.shortcuts_dialog import ShortcutsDialog


class FakeSystem:
    """Stands in for hotkey_win.SystemHotkeys: refuses the keys named in `refuse`."""

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.bound: dict[str, str] = {}
        self.on_press = None

    def register(self, bindings, on_press):
        self.on_press = on_press
        failed = {a: f"{k.text} is used by another app" for a, k in bindings.items() if k.text in self.refuse}
        self.bound = {a: k.text for a, k in bindings.items() if a not in failed}
        return failed

    def unregister_all(self):
        self.bound = {}

    def press(self, key: str) -> None:
        for action, text in dict(self.bound).items():
            if text == key and self.on_press:
                self.on_press(action)


class Setup:
    def __init__(self, qtbot, tmp_path, refuse=()):
        self.qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
        self.win = QMainWindow()
        self.win.qs = self.qs  # type: ignore[attr-defined]
        qtbot.addWidget(self.win)
        self.cap_system, self.rec_system = FakeSystem(refuse), FakeSystem(refuse)
        self.capture = CaptureFlow(self.win, delay_s=lambda: 0, monitor=lambda: 0, qsettings=self.qs)
        self.capture.setup_hotkeys(True, system=self.cap_system)
        self.recorder = RecorderFlow(self.win)  # type: ignore[arg-type]
        self.recorder.setup_hotkey(True, system=self.rec_system)
        self.dlg = ShortcutsDialog(self.capture, self.recorder, self.qs)
        qtbot.addWidget(self.dlg)
        self.started: list[str] = []
        self.capture.start = lambda mode, **kw: self.started.append(mode)  # type: ignore[method-assign]

    def bound(self) -> dict[str, str]:
        return {**self.cap_system.bound, **self.rec_system.bound}

    def type_key(self, action: str, text: str) -> None:
        from PySide6.QtGui import QKeySequence

        self.dlg.rows[action].edit.setKeySequence(QKeySequence(text))

    def note(self, action: str) -> str:
        return self.dlg.rows[action].note.text()


@pytest.fixture
def s(qtbot, tmp_path):
    return Setup(qtbot, tmp_path)


def test_preset_saves_all(s):
    s.dlg.preset.setCurrentIndex(s.dlg.preset.findData("printscreen"))
    s.dlg._on_preset(s.dlg.preset.currentIndex())
    s.dlg.save_btn.click()
    expected = hotkeys.PRESETS["printscreen"]
    assert s.bound() == expected
    assert {a: s.qs.value(f"hotkeys/{a}") for a in hotkeys.ACTIONS} == expected
    assert s.capture.key_text("region") == "Shift+Print"
    assert s.dlg.result() == s.dlg.DialogCode.Accepted


def test_duplicate_blocks_save(s):
    s.type_key("window", "F10")  # Region has F10
    assert "Region" in s.note("window") and s.note("window").startswith("Also used by")
    assert "Window" in s.note("region")
    assert not s.dlg.save_btn.isEnabled()
    s.type_key("window", "F11")
    assert s.dlg.save_btn.isEnabled()


def test_windows_warning_shown(s):
    assert "context menu" in s.note("repeat_region")  # Shift+F10 by default
    assert s.dlg.save_btn.isEnabled()  # a warning, not an error
    s.type_key("full", "Alt+F4")
    assert "closes the front window" in s.note("full") and s.dlg.save_btn.isEnabled()


def test_refused_key_kept(qtbot, tmp_path):
    s = Setup(qtbot, tmp_path, refuse={"Print"})
    s.type_key("full", "Print")
    s.type_key("window", "Ctrl+Shift+4")
    s.dlg.save_btn.click()
    assert "Print is used by another app" in s.note("full") and "kept F9" in s.note("full")
    assert s.dlg.rows["full"].text() == "F9"
    assert s.bound()["full"] == "F9" and s.bound()["window"] == "Ctrl+Shift+4"
    assert s.qs.value("hotkeys/full") == "F9" and s.qs.value("hotkeys/window") == "Ctrl+Shift+4"
    assert s.dlg.result() != s.dlg.DialogCode.Accepted  # stays open


def test_old_key_released(s):
    s.type_key("window", "Ctrl+Shift+3")
    s.type_key("repeat_region", "Ctrl+Shift+6")
    s.dlg.save_btn.click()
    s.cap_system.press("F11")
    assert s.started == []
    s.cap_system.press("Ctrl+Shift+3")
    assert s.started == ["window"]


def test_cancel_changes_nothing(s):
    s.type_key("region", "Ctrl+Shift+2")
    s.dlg.cancel_btn.click()
    assert s.bound()["region"] == "F10"
    assert s.capture.key_text("region") == "F10"
    assert s.qs.value("hotkeys/region") is None
    assert s.dlg.result() == s.dlg.DialogCode.Rejected


def test_reset_row_and_blank_key(s):
    s.type_key("region", "Ctrl+Shift+2")
    s.dlg.rows["region"].reset.click()
    assert s.dlg.rows["region"].text() == "F10"
    s.dlg.rows["region"].edit.clear()
    assert s.note("region") == "Press one key, with Ctrl, Alt or Shift if you like."
    assert not s.dlg.save_btn.isEnabled()
