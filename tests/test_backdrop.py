"""Mica backdrop: support check and the DWM call (faked; no Windows needed)."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow

from snapdoc.gui import backdrop


class FakeDwm:
    def __init__(self, result=0, raises=False):
        self.result = result
        self.raises = raises
        self.calls = []

    def set_window_attribute(self, hwnd, attribute, value):
        if self.raises:
            raise OSError("no dwm")
        self.calls.append((hwnd, attribute, value))
        return self.result


def test_supported_builds():
    assert backdrop.mica_supported("win32", 22621)
    assert backdrop.mica_supported("win32", 26100)
    assert not backdrop.mica_supported("win32", 22000)
    assert not backdrop.mica_supported("linux", 22621)
    assert not backdrop.mica_supported("win32", None)


def test_apply_calls_dwm(qapp):
    w = QMainWindow()
    dwm = FakeDwm()
    assert backdrop.apply_mica(w, dwm, platform="win32", build=22621) is True
    assert dwm.calls == [(int(w.winId()), 38, 2)]
    assert w.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    assert "transparent" in w.styleSheet()


def test_failure_changes_nothing(qapp):
    for dwm in (FakeDwm(result=-1), FakeDwm(raises=True)):
        w = QMainWindow()
        w.setStyleSheet("QLabel { color: red; }")
        assert backdrop.apply_mica(w, dwm, platform="win32", build=22621) is False
        assert not w.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        assert w.styleSheet() == "QLabel { color: red; }"


def test_noop_off_windows(qapp):
    w = QMainWindow()
    dwm = FakeDwm()
    assert backdrop.apply_mica(w, dwm, platform="linux", build=None) is False
    assert backdrop.apply_mica(w, dwm, platform="win32", build=22000) is False
    assert dwm.calls == []
    assert w.styleSheet() == ""
