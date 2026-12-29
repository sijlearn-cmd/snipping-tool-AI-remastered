"""Export split button: one Export button that remembers the last format (card 44)."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog, QMessageBox, QToolBar, QToolButton, QWidget

from snapdoc import capture
from snapdoc.document import Document
from snapdoc.geometry import MonitorInfo
from snapdoc.gui import export_dialog, export_flow
from snapdoc.gui import main_window as mw


@pytest.fixture
def qs(tmp_path):
    return QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)


def _make_window(qtbot, tmp_path, qs, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


@pytest.fixture(autouse=True)
def dialog(monkeypatch):
    """Stand-in for the Export dialog: OK straight away, and note that it opened (tests set `.cancel`)."""
    state = {"opened": 0, "cancel": False, "tweak": None}

    def fake_exec(self):
        state["opened"] += 1
        if state["cancel"]:
            self.reject()
            return 0
        if state["tweak"]:
            state["tweak"](self)
        self.accept()
        return 1

    monkeypatch.setattr(export_dialog.ExportDialog, "exec", fake_exec)
    return state


@pytest.fixture
def window(qtbot, tmp_path, qs, monkeypatch):
    shown = []
    for name in ("warning", "critical", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda *a, _n=name: shown.append(_n))
    return _make_window(qtbot, tmp_path, qs, monkeypatch)


@pytest.fixture
def save_to(monkeypatch, tmp_path):
    """Make the save dialog answer with a file in tmp_path; returns the dialog titles asked for."""
    asked = []

    def fake(parent, title, default, label):
        asked.append(title)
        return str(tmp_path / "out"), ""

    monkeypatch.setattr(QFileDialog, "getSaveFileName", fake)
    monkeypatch.setattr(export_flow.QDesktopServices, "openUrl", lambda url: None)
    return asked


def _with_step(window):
    window.add_image(Image.new("RGB", (200, 150), "white"), caption="x")


def _button(window) -> QToolButton:
    b = window.findChild(QToolBar).widgetForAction(window.actions["export"])
    assert isinstance(b, QToolButton)
    return b


def test_last_format_defaults_to_word(qs):
    assert export_flow.last_format(qs) == "docx"


def test_unknown_saved_format_falls_back(qs):
    qs.setValue("export/last_format", "rtf")
    assert export_flow.last_format(qs) == "docx"
    export_flow.remember_format(qs, "nonsense")  # ignored
    assert qs.value("export/last_format") == "rtf"
    export_flow.remember_format(qs, "pdf")
    assert export_flow.last_format(qs) == "pdf"


def test_first_run_shows_one_accent_split_button(window):
    button = _button(window)
    assert button.text() == "Export report"
    assert "Word" in button.toolTip()
    assert button.popupMode() == QToolButton.ToolButtonPopupMode.MenuButtonPopup
    assert button.property("accent") == "true"
    names = {a.objectName() for a in window.findChild(QToolBar).actions()}
    assert not names & {"export_docx", "export_pdf", "export_html", "export_md", "export_json"}


def test_menu_lists_formats_with_icons(window):
    menu = window.actions["export"].menu()
    # The Quality sub-menu and its separator (card 60) follow the formats.
    formats = [a for a in menu.actions() if not a.isSeparator() and a.menu() is None]
    assert [a.text() for a in formats] == ["Word", "PDF", "HTML", "Markdown", "JSON"]
    assert all(not a.icon().isNull() for a in formats)


def test_main_click_uses_last_format(window, qs, save_to):
    _with_step(window)
    qs.setValue("export/last_format", "pdf")
    window.actions["export"].trigger()
    assert save_to == ["Export PDF"]


def test_menu_choice_exports_and_is_remembered(qtbot, tmp_path, qs, monkeypatch, save_to):
    window = _make_window(qtbot, tmp_path, qs, monkeypatch)
    _with_step(window)
    pdf = next(a for a in window.actions["export"].menu().actions() if a.text() == "PDF")
    pdf.trigger()
    assert (tmp_path / "out.pdf").exists()
    assert qs.value("export/last_format") == "pdf"
    assert _button(window).text() == "Export report"
    assert "PDF" in _button(window).toolTip()
    window.close()
    again = _make_window(qtbot, tmp_path, qs, monkeypatch)  # a restart
    assert _button(again).text() == "Export report"
    assert "PDF" in _button(again).toolTip()


def test_cancel_keeps_format(window, qs, monkeypatch):
    _with_step(window)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: ("", ""))
    window.export("pdf")
    assert qs.value("export/last_format") is None
    assert _button(window).text() == "Export report"
    assert "Word" in _button(window).toolTip()


def test_no_steps_keeps_format(window, qs):
    window.export("pdf")
    assert qs.value("export/last_format") is None


def test_only_one_accent_button(window):
    accents = [w for w in window.findChildren(QWidget) if w.property("accent") == "true"]
    assert len(accents) == 1


# ---- card 61: size feedback after export ----
def _notice(window):
    return window.size_notice


def _set_quality(window, qid):
    window.set_image_quality(qid)


def test_status_shows_size_and_quality(window, save_to):
    _with_step(window)
    window.export("pdf")
    msg = window.statusBar().currentMessage()
    assert msg.startswith("Exported out.pdf, ") and msg.endswith(" (Standard)")
    assert "MB" in msg or "KB" in msg


def test_markdown_says_original_screenshots(window, save_to):
    _with_step(window)
    window.export("md")
    assert window.statusBar().currentMessage().endswith("(original screenshots)")


_REAL_EXPORT = export_flow.export_report


def _big(monkeypatch, tmp_path, size=23_000_000):
    real = _REAL_EXPORT

    def fake(kind, steps, settings, path, template):
        real(kind, steps, settings, path, template)
        with open(path, "ab") as f:
            f.write(b"0" * size)

    monkeypatch.setattr(export_flow, "export_report", fake)


def test_big_file_offers_reexport_at_standard(window, save_to, monkeypatch, tmp_path):
    _with_step(window)
    _set_quality(window, "original")
    _big(monkeypatch, tmp_path)
    window.export("pdf")
    n = _notice(window)
    assert n.isVisible() and "This file is 23 MB, which may be too big to email." in n.label.text()
    assert n.reexport_btn.isVisible()
    n.close_btn.click()
    assert not n.isVisible()


def test_reexport_switches_to_standard(window, save_to, monkeypatch, tmp_path):
    _with_step(window)
    _set_quality(window, "original")
    _big(monkeypatch, tmp_path)
    window.export("pdf")
    asked = len(save_to)
    _big(monkeypatch, tmp_path, size=10)  # the second export comes out small
    _notice(window).reexport_btn.click()
    assert window.doc.settings.image_quality == "standard"
    assert len(save_to) == asked  # same path, no dialog
    assert not _notice(window).isVisible()
    assert window.statusBar().currentMessage().endswith("(Standard)")


def test_big_file_at_standard_has_no_button(window, save_to, monkeypatch, tmp_path):
    _with_step(window)
    _big(monkeypatch, tmp_path)
    window.export("pdf")
    n = _notice(window)
    assert n.isVisible() and "fewer steps" in n.label.text()
    assert not n.reexport_btn.isVisible()


def test_cancelled_export_shows_nothing(window, monkeypatch):
    _with_step(window)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: ("", ""))
    window.export("pdf")
    assert not window.statusBar().currentMessage().startswith("Exported")
    assert not _notice(window).isVisible()


# ---------- card 81: Export opens the Export dialog first ----------
def test_export_shows_dialog_first(window, qs, save_to, dialog):
    _with_step(window)
    _with_step(window)
    qs.setValue("export/last_format", "pdf")
    seen = []
    orig = export_dialog.ExportDialog.__init__

    def spy(self, settings, templates, kind="docx", parent=None):
        seen.append(kind)
        orig(self, settings, templates, kind, parent)

    export_dialog.ExportDialog.__init__ = spy
    try:
        window.actions["export"].trigger()
    finally:
        export_dialog.ExportDialog.__init__ = orig
    assert dialog["opened"] == 1
    assert seen == ["pdf"]
    assert save_to == ["Export PDF"]


def test_dialog_changes_sync_panel(window, save_to, dialog):
    _with_step(window)
    assert not window.doc.settings.watermark_on
    dialog["tweak"] = lambda d: d.form.f_wm_on.setChecked(True)
    window.export("pdf")
    assert window.doc.settings.watermark_on
    assert window.doc.settings.watermark_on
    assert save_to == ["Export PDF"]


def test_cancel_dialog_no_save(window, qs, save_to, dialog):
    _with_step(window)
    dialog["cancel"] = True
    dialog["tweak"] = lambda d: d.form.f_wm_on.setChecked(True)
    window.export("pdf")
    assert save_to == []
    assert not window.doc.settings.watermark_on
    assert qs.value("export/last_format") is None


def test_reexport_skips_dialog(window, save_to, dialog, monkeypatch, tmp_path):
    _with_step(window)
    _big(monkeypatch, tmp_path)
    window.set_image_quality("high")
    window.export("pdf")
    opened = dialog["opened"]
    _big(monkeypatch, tmp_path, size=10)
    window._reexport_at_standard()
    assert dialog["opened"] == opened


def test_no_steps_no_dialog(window, save_to, dialog):
    window.export("pdf")
    assert dialog["opened"] == 0
    assert save_to == []


# ---------- card 134: warn before leaving out steps with a missing screenshot ----------
@pytest.fixture
def warning_box(monkeypatch):
    """Stand-in for the warning's exec(): records it and clicks the button named in `answer`."""
    state = {"answer": "Export anyway", "seen": []}

    def fake_exec(self):
        buttons = {b.text(): b for b in self.buttons()}
        state["seen"].append((self.text(), sorted(buttons)))
        buttons[state["answer"]].click()
        return 0

    monkeypatch.setattr(QMessageBox, "exec", fake_exec)
    return state


def _hide_steps(window, tmp_path, count):
    """Give the window's document `count` steps whose screenshot file has gone missing."""
    other = Document.new(tmp_path / "other")
    for _ in range(count):
        other.add_image(Image.new("RGB", (20, 20), "white"))
    other.save()
    for png in other.folder.rglob("*.png"):
        png.unlink()
    window.doc.hidden = Document.open(other.folder).hidden
    assert len(window.doc.hidden) == count


@pytest.mark.parametrize(
    ("count", "wording"), [(1, "1 step will be left out"), (2, "2 steps will be left out")]
)
def test_export_warns_about_hidden_steps(window, save_to, warning_box, tmp_path, count, wording):
    _with_step(window)
    _hide_steps(window, tmp_path, count)
    window.export("pdf")
    [(text, buttons)] = warning_box["seen"]
    assert wording in text
    assert buttons == ["Cancel", "Export anyway"]
    assert (tmp_path / "out.pdf").exists()


def test_export_cancelled_writes_nothing(window, qs, save_to, dialog, warning_box, tmp_path):
    _with_step(window)
    _hide_steps(window, tmp_path, 1)
    warning_box["answer"] = "Cancel"
    window.export("pdf")
    assert len(warning_box["seen"]) == 1
    assert dialog["opened"] == 0
    assert save_to == []
    assert not (tmp_path / "out.pdf").exists()
    assert qs.value("export/last_format") is None


def test_no_warning_without_hidden_steps(window, save_to, warning_box, tmp_path):
    _with_step(window)
    window.export("pdf")
    assert warning_box["seen"] == []
    assert (tmp_path / "out.pdf").exists()
