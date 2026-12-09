"""Copy the text from a step (card 70). Text reading uses a fake engine, never the real download."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtGui import QGuiApplication

from snapdoc import capture, ocr
from snapdoc.gui import main_window as mw
from snapdoc.gui import step_flow
from snapdoc.imaging.annotations import Redact


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _quad(x, y, w, h):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


@pytest.fixture(autouse=True)
def _reset_engine():
    ocr.set_engine(None)
    yield
    ocr.set_engine(None)


def _add_step(window):
    step = window.doc.add_image(Image.new("RGB", (400, 200), "white"))
    window.step_flow.refresh(step.id)
    return step


def _copy(qtbot, window, expect: str):
    """Trigger Copy text and wait until the status bar shows the result."""
    window.step_flow.copy_text()
    qtbot.waitUntil(lambda: window.statusBar().currentMessage().startswith(expect), timeout=5000)


def test_menu_has_copy_text(window):
    _add_step(window)
    panel = window.steps_panel
    menu = panel._build_menu(panel.list.visualItemRect(panel.list.item(0)).center())
    texts = [a.text() for a in menu.actions() if not a.isSeparator()]
    assert texts[:3] == ["Copy image", "Copy caption", "Copy text"]


def test_copies_lines_in_order(qtbot, window):
    _add_step(window)
    lines = [
        (_quad(10, 100, 200, 20), "third", 0.9),
        (_quad(10, 10, 200, 20), "Error 4012: session expired", 0.9),
        (_quad(10, 50, 200, 20), "second", 0.9),
    ]
    ocr.set_engine(lambda img: lines)
    QGuiApplication.clipboard().setText("before")
    window.step_flow.copy_text()
    assert window.statusBar().currentMessage() == "Reading text…"
    qtbot.waitUntil(lambda: window.statusBar().currentMessage().startswith("Copied"), timeout=5000)
    assert QGuiApplication.clipboard().text() == "Error 4012: session expired\nsecond\nthird"
    assert window.statusBar().currentMessage() == "Copied 3 lines of text"


def test_redacted_text_not_copied(qtbot, window):
    step = _add_step(window)
    window.doc.add_annotation(step.id, Redact(x=0, y=0, w=200, h=100, mode="black"))

    def engine(img):
        # a real engine can only read what is visible: the email sits at (10, 10), under the redaction
        found = []
        if img.getpixel((50, 50)) != (0, 0, 0):
            found.append((_quad(10, 10, 150, 20), "me@example.com", 0.9))
        found.append((_quad(10, 150, 150, 20), "visible text", 0.9))
        return found

    ocr.set_engine(engine)
    QGuiApplication.clipboard().setText("")
    _copy(qtbot, window, "Copied")
    clip = QGuiApplication.clipboard().text()
    assert "me@example.com" not in clip
    assert clip == "visible text"


def test_no_text_message(qtbot, window):
    _add_step(window)
    ocr.set_engine(lambda img: [])
    QGuiApplication.clipboard().setText("keep me")
    _copy(qtbot, window, "No text found")
    assert window.statusBar().currentMessage() == "No text found on this step"
    assert QGuiApplication.clipboard().text() == "keep me"


def test_missing_ocr_calls_setup(window, monkeypatch):
    _add_step(window)
    monkeypatch.setattr(ocr, "available", lambda models=None: False)
    asked = []

    def declined(parent=None):
        asked.append(parent)
        return False

    monkeypatch.setattr(step_flow, "ensure_ocr", declined)
    window.step_flow.copy_text()
    assert len(asked) == 1
    assert "not available" in window.statusBar().currentMessage()
