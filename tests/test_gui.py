"""GUI smoke tests: the window runs offscreen and the screen capture is mocked.

`qtbot` comes from pytest-qt. It creates the QApplication and can click,
type and wait for signals like a user would. `monkeypatch` (built into pytest)
swaps a function for a fake one during a single test only.
Region-overlay tests live in test_region_selector.py, editing tools in test_gui_tools.py.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QFileDialog, QMessageBox, QToolBar, QWidget

from snapdoc import capture, session
from snapdoc.geometry import MonitorInfo
from snapdoc.gui import export_dialog
from snapdoc.gui import main_window as mw


@pytest.fixture(autouse=True)
def _export_dialog_accepts(monkeypatch):
    """Export opens a modal dialog first (card 81); answer OK at once so tests don't hang."""

    def fake_exec(self):
        self.accept()
        return 1

    monkeypatch.setattr(export_dialog.ExportDialog, "exec", fake_exec)


@pytest.fixture(autouse=True)
def _shortcuts_dialog_stub(monkeypatch):
    """More > Shortcuts… opens a modal dialog (card 78); don't block: tests drive window.shortcuts_dialog."""
    from snapdoc.gui import shortcuts_dialog

    monkeypatch.setattr(shortcuts_dialog.ShortcutsDialog, "exec", lambda self: 0)


@pytest.fixture
def fake_capture(monkeypatch):
    """Replace the real screen grab with a generated image."""
    calls = []

    def grab(monitor=0):
        calls.append(monitor)
        return Image.new("RGB", (1600, 1600), (30, 90, 160))

    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    monkeypatch.setattr(capture, "grab", grab)
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 1600, 1600)])
    return calls


@pytest.fixture
def no_dialogs(monkeypatch):
    """Record message boxes instead of showing them (a real one would wait forever for a click)."""
    shown = []
    for name in ("warning", "critical", "information"):
        monkeypatch.setattr(QMessageBox, name, lambda *a, _n=name: shown.append((_n, a[2])))
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.Yes)
    return shown


@pytest.fixture
def qsettings(tmp_path):
    return QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat)


@pytest.fixture
def window(qtbot, tmp_path, qsettings, fake_capture, no_dialogs):
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _session_json(w) -> dict:
    return json.loads((w.doc.folder / session.SESSION_FILE).read_text())


def test_starts_with_empty_autosaved_session(window):
    assert window.steps_panel.list.count() == 0
    assert _session_json(window)["steps"] == []


def test_toolbar_is_built_from_specs(window):
    assert set(window.actions) == {spec.id for spec in mw.MAIN_TOOLBAR}


def test_right_click_menu_cannot_hide_the_toolbar(window):
    menu = window.createPopupMenu()
    assert menu is None or not any(a.isVisible() for a in menu.actions())
    assert window.findChild(QToolBar).isVisibleTo(window)


def test_full_screen_capture_adds_step(qtbot, window, fake_capture):
    window.capture_flow.start("full")
    qtbot.waitUntil(lambda: window.steps_panel.list.count() == 1, timeout=3000)
    assert fake_capture  # the mocked grab was used
    with Image.open(window.doc.steps[0].image_path) as im:
        assert im.size == (1600, 1600)  # stored at native resolution
    assert len(_session_json(window)["steps"]) == 1
    qtbot.waitUntil(window.isVisible)  # window comes back after capture


def test_caption_is_autosaved(qtbot, window):
    window.add_image(Image.new("RGB", (200, 100)))
    qtbot.keyClicks(window.editor.caption, "Click Login")
    qtbot.waitUntil(lambda: _session_json(window)["steps"][0]["caption"] == "Click Login", timeout=3000)
    assert window.steps_panel.list.item(0).text() == "1. Click Login"


def test_session_reopens_on_next_launch(qtbot, tmp_path, qsettings, window):
    window.add_image(Image.new("RGB", (200, 100)), caption="first")
    window.header.f_tester.setText("Ann")
    window.close()  # flushes pending autosave
    again = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(again)
    assert again.steps_panel.list.count() == 1
    assert again.doc.settings.tester == "Ann"
    assert again.doc.steps[0].caption == "first"
    assert again.header.f_tester.text() == "Ann"


def test_reorder_and_delete(window):
    for c in ("a", "b", "c"):
        window.add_image(Image.new("RGB", (50, 50)), caption=c)
    window.steps_panel.list.setCurrentRow(2)
    window.move_selected(-1)
    assert [s.caption for s in window.doc.steps] == ["a", "c", "b"]
    window.steps_panel.list.clearSelection()
    window.steps_panel.list.setCurrentRow(0)
    window.steps_panel_delete()
    assert [s["caption"] for s in _session_json(window)["steps"]] == ["c", "b"]


def test_drag_reorder_updates_document(window):
    for c in ("a", "b"):
        window.add_image(Image.new("RGB", (50, 50)), caption=c)
    ids = window.steps_panel.ids()
    window.steps_panel.orderChanged.emit(list(reversed(ids)))
    assert [s.caption for s in window.doc.steps] == ["b", "a"]


def _tweak_dialog(monkeypatch, fn, accept=True):
    """Make the next Export dialog run `fn(dialog)` before it answers OK (or Cancel)."""

    def fake_exec(self):
        fn(self)
        if accept:
            self.accept()
        return 1 if accept else 0

    monkeypatch.setattr(export_dialog.ExportDialog, "exec", fake_exec)


def test_watermark_toggle_syncs_preview(window, monkeypatch):
    _tweak_dialog(monkeypatch, lambda d: d.form.f_wm_on.setChecked(True))
    window.report_settings_item.trigger()
    assert window.doc.settings.watermark_on
    assert window.editor.preview.wm == window.doc.settings.watermark_text
    _tweak_dialog(monkeypatch, lambda d: d.form.f_wm_on.setChecked(False))
    window.report_settings_item.trigger()
    assert window.editor.preview.wm is None


def test_template_choice_is_saved(qtbot, window, monkeypatch):
    def pick(d):
        d.form.f_template.setCurrentIndex(d.form.f_template.findData("landscape"))

    _tweak_dialog(monkeypatch, pick)
    window.report_settings_item.trigger()
    assert window.doc.settings.template == "landscape"
    window.flush_save()
    assert _session_json(window)["settings"]["template"] == "landscape"


def test_user_template_appears_in_dropdown(qtbot, tmp_path, qsettings, fake_capture, no_dialogs):
    (tmp_path / "templates").mkdir()
    (tmp_path / "templates" / "acme.json").write_text('{"id": "acme", "name": "ACME"}')
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    dlg = export_dialog.ExportDialog(w.doc.settings, w.templates)
    qtbot.addWidget(dlg)
    assert dlg.form.f_template.findData("acme") >= 0


@pytest.mark.parametrize("kind", ["docx", "pdf"])
def test_export(monkeypatch, tmp_path, window, kind):
    window.add_image(Image.new("RGB", (400, 300), "white"), caption="x")
    out = tmp_path / f"out.{kind}"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: (str(out), ""))
    opened = []
    from snapdoc.gui import export_flow

    monkeypatch.setattr(export_flow.QDesktopServices, "openUrl", lambda url: opened.append(url))
    window.export(kind)
    assert out.exists() and out.stat().st_size > 0
    assert opened


def test_json_format_registered():
    from snapdoc.gui import export_flow

    assert export_flow.FORMATS["json"] == (".json", "JSON data (*.json)")
    export = next(spec for spec in mw.MAIN_TOOLBAR if spec.id == "export")
    assert export.menu[-2:] == ("export_md", "export_json")
    spec = next(spec for spec in mw.MAIN_TOOLBAR if spec.id == "export_json")
    assert spec.text == "JSON" and spec.icon == "json"
    assert spec.tip == "JSON: export .json plus an images folder"


def test_export_json_writes_file(monkeypatch, tmp_path, window):
    window.add_image(Image.new("RGB", (400, 300), "white"), caption="x")
    out = tmp_path / "report"  # no extension: .json must be added
    seen = {}

    def fake_dialog(*a, **k):
        seen["filter"] = a[3]
        return str(out), ""

    monkeypatch.setattr(QFileDialog, "getSaveFileName", fake_dialog)
    from snapdoc.gui import export_flow

    monkeypatch.setattr(export_flow.QDesktopServices, "openUrl", lambda url: None)
    window.export("json")
    assert seen["filter"] == "JSON data (*.json)"
    saved = tmp_path / "report.json"
    assert saved.exists() and saved.stat().st_size > 0
    assert (tmp_path / "report_json_images").is_dir()


def test_export_json_without_steps_writes_nothing(monkeypatch, tmp_path, window):
    told = []
    from snapdoc.gui import export_flow

    monkeypatch.setattr(export_flow.QMessageBox, "information", lambda *a: told.append(a[2]))
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: pytest.fail("dialog must not open"))
    window.export("json")
    assert told == ["Capture at least one screenshot first."]


def test_capture_error_is_shown_not_crashed(monkeypatch, window, no_dialogs):
    def refuse(*a, **k):
        raise capture.CaptureError(capture.WAYLAND_MSG)

    monkeypatch.setattr(capture, "check_supported", refuse)
    from snapdoc.gui import capture_flow

    monkeypatch.setattr(capture_flow.QMessageBox, "warning", lambda *a: no_dialogs.append(("warning", a[2])))
    window.capture_flow.start("region")
    assert no_dialogs and "Wayland" in no_dialogs[-1][1]
    assert window.isVisible() and not window.capture_flow.busy


def test_damaged_last_session_falls_back_to_new(qtbot, tmp_path, qsettings, fake_capture, no_dialogs):
    bad = tmp_path / "sessions" / "bad"
    bad.mkdir(parents=True)
    (bad / session.SESSION_FILE).write_text("not json")
    qsettings.setValue("last_session", str(bad))
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    assert no_dialogs and Path(w.doc.folder) != bad


def test_new_session_keeps_tester_and_template(window):
    window.header.f_tester.setText("Ann")
    window.doc.settings.title = "Run 1"
    window.new_session()
    assert window.doc.settings.tester == "Ann"
    assert window.doc.settings.title != "Run 1"
    assert window.header.f_tester.text() == "Ann"


def test_status_and_notes_are_saved_and_shown(qtbot, window):
    window.add_image(Image.new("RGB", (200, 100)))
    ed = window.editor
    qtbot.keyClick(ed, Qt.Key_F, Qt.ControlModifier | Qt.ShiftModifier)  # Ctrl+Shift+F = fail
    assert ed.status_buttons["fail"].isChecked()
    assert _session_json(window)["steps"][0]["extra"]["status"] == "fail"
    assert window.steps_panel.list.item(0).toolTip() == "Result: Fail"
    ed.status_buttons["pass"].click()  # switching keeps only one lit
    assert [s for s, b in ed.status_buttons.items() if b.isChecked()] == ["pass"]
    ed.status_buttons["pass"].click()  # clicking again clears
    assert "status" not in window.doc.steps[0].extra
    qtbot.keyClicks(ed.notes["expected"], "Total is 10")
    qtbot.waitUntil(
        lambda: _session_json(window)["steps"][0]["extra"] == {"expected": "Total is 10"}, timeout=3000
    )


def test_test_case_id_is_saved(qtbot, window):
    qtbot.keyClicks(window.header.f_case, "TC-12")
    qtbot.waitUntil(lambda: _session_json(window)["settings"]["test_case_id"] == "TC-12", timeout=3000)


def test_apply_theme_sets_stylesheet(qapp):
    from snapdoc.gui import theme

    for name in ("light", "dark"):
        theme.apply_theme(qapp, name)
        assert theme.tokens(name)["window"] in qapp.styleSheet()
    assert theme.tokens("dark") != theme.tokens("light")
    assert theme.tokens("no-such-theme") == theme.LIGHT  # unknown name falls back to light
    assert theme.tokens("system") in (theme.LIGHT, theme.DARK)
    qapp.setStyleSheet("")


def test_more_menu_theme_items(qapp, window, qsettings):
    from snapdoc.gui import theme

    qsettings.setValue("theme", "light")
    more = window.actions["more"].menu()
    assert [a.text() for a in more.actions() if not a.isSeparator()] == [
        "New session",
        "Open session…",
        "Mini mode",
        "Theme",
        "Report settings\u2026",
        "Show quick card after capture",
        "Captions from clicks",
        "Shortcuts\u2026",
    ]
    items = {a.text(): a for a in window.theme_menu.actions()}
    assert list(items) == ["Light", "Dark", "Navy and sky", "System"]
    assert all(a.isCheckable() for a in items.values())
    window.theme_menu.actions()[0].setChecked(True)
    items["Dark"].trigger()
    assert theme.saved_theme(qsettings) == "dark"
    assert items["Dark"].isChecked() and not items["Light"].isChecked()
    assert theme.DARK["window"] in qapp.styleSheet()
    assert theme.current_tokens() == theme.DARK
    items["System"].trigger()
    assert theme.saved_theme(qsettings) == "system"
    qapp.setStyleSheet("")


def test_theme_checked_item_follows_saved_choice(qtbot, tmp_path, qsettings):
    qsettings.setValue("theme", "dark")
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    assert [a.isChecked() for a in w.theme_menu.actions()] == [False, True, False, False]


def test_toolbar_fits_1024_px(qapp, window):
    from PySide6.QtWidgets import QToolBar

    from snapdoc.gui import theme

    theme.apply_theme(qapp, "light")  # padding comes from the style sheet
    try:
        window.resize(1024, 700)
        window.show()
        qapp.processEvents()
        bar = window.findChild(QToolBar)
        ext = bar.findChild(QWidget, "qt_toolbar_ext_button")
        assert ext is None or not ext.isVisible()
    finally:
        qapp.setStyleSheet("")


def test_toolbar_order_and_labels(window):
    from PySide6.QtWidgets import QToolBar, QToolButton

    bar = window.findChild(QToolBar)
    names = []
    for a in bar.actions():
        w = bar.widgetForAction(a)
        if a.isSeparator():
            names.append("|")
        elif w is not None and w.objectName() == "toolbar_spacer":
            names.append("<>")
        else:
            names.append(a.objectName())
    assert names == [
        "new_capture", "record", "|", "import", "<>",
        "export", "|", "more",
    ]  # fmt: skip
    for a in bar.actions():
        button = bar.widgetForAction(a)
        if isinstance(button, QToolButton):
            icon_only = a.objectName() == "more"
            style = button.toolButtonStyle()
            assert (style == Qt.ToolButtonStyle.ToolButtonIconOnly) == icon_only, a.objectName()
    assert bar.iconSize().width() == 20


def test_capture_options_live_in_the_new_capture_menu(window):
    menu = window.actions["new_capture"].menu()
    menu_widgets = [a.defaultWidget() for a in menu.actions() if hasattr(a, "defaultWidget")]
    assert window.delay in menu_widgets and window.monitor in menu_widgets
    assert (window.delay.minimum(), window.delay.maximum()) == (0, 10)
    assert window.monitor.itemText(0) == "All screens"
    window.delay.setValue(4)
    assert window.capture_flow.delay_s() == 4  # a capture reads the same widgets
    assert window.capture_flow.monitor() == window.monitor.currentData()


# ---------- card 106: one New capture button with a mode menu ----------
def _started(window, monkeypatch) -> list[str]:
    """Record the modes the capture flow is asked to start (no real grab)."""
    modes: list[str] = []
    monkeypatch.setattr(window.capture_flow, "start", lambda mode, from_hotkey=False: modes.append(mode))
    return modes


def _menu_action(window, text):
    return next(a for a in window.actions["new_capture"].menu().actions() if a.text() == text)


def _bar_widths(window, qtbot, width):
    window.resize(width, 700)
    qtbot.wait(50)
    return window.findChild(QToolBar)


def test_toolbar_labels_fit_at_1280(window, qtbot):
    from PySide6.QtWidgets import QToolButton

    bar = _bar_widths(window, qtbot, 1280)
    for a in bar.actions():
        button = bar.widgetForAction(a)
        if isinstance(button, QToolButton) and a.objectName() != "more":
            assert button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextBesideIcon, a.objectName()
            assert button.width() >= button.sizeHint().width(), a.objectName()  # label not cut
    assert window.actions["new_capture"].text() == "New capture"
    assert window.actions["record"].text() == "Record clicks"
    assert window.actions["export"].text().startswith("Export report")


def test_no_overflow_at_1024(window, qtbot):
    from PySide6.QtWidgets import QToolButton

    bar = _bar_widths(window, qtbot, 1024)
    ext = bar.findChild(QToolButton, "qt_toolbar_ext_button")
    assert ext is None or not ext.isVisible()


def test_new_capture_defaults_to_region(window, monkeypatch):
    modes = _started(window, monkeypatch)
    window.actions["new_capture"].trigger()
    assert modes == ["region"]
    assert window.actions["new_capture"].toolTip().startswith("New capture: Region (")


def test_new_capture_repeats_last_mode(window, monkeypatch):
    modes = _started(window, monkeypatch)
    _menu_action(window, "Window").trigger()
    window.actions["new_capture"].trigger()
    assert modes == ["window", "window"]
    assert window.qs.value("capture/last_mode") == "window"
    assert window.actions["new_capture"].toolTip().startswith("New capture: Window (")


def test_unknown_last_mode_falls_back_to_region(window, monkeypatch):
    window.qs.setValue("capture/last_mode", "teleport")
    modes = _started(window, monkeypatch)
    window.actions["new_capture"].trigger()
    assert modes == ["region"]


def test_mode_menu_order(window):
    menu = window.actions["new_capture"].menu()
    items = []
    for a in menu.actions():
        if a.isSeparator():
            items.append("-")
        elif hasattr(a, "defaultWidget"):
            items.append("delay" if a.defaultWidget() is window.delay else "monitor")
        else:
            items.append(a.objectName())
    assert items == [
        "capture_region", "capture_window", "capture_full", "capture_repeat", "-", "delay", "monitor",
    ]  # fmt: skip
    assert [a.text() for a in menu.actions()[:4]] == ["Region", "Window", "Full screen", "Repeat last region"]


def test_hotkey_tips_still_name_the_keys(window):
    assert (
        window.actions["capture_region"].toolTip().endswith("(F10)")
        or "F10" in window.actions["capture_region"].toolTip()
    )


def test_record_button_shows_recording_state(window, monkeypatch):
    monkeypatch.setattr(window.recorder_flow, "start", lambda: None)  # no real mouse hook here
    monkeypatch.setattr(window.recorder_flow, "stop", lambda: None)
    rec = window.actions["record"]
    button = window.findChild(QToolBar).widgetForAction(rec)
    assert rec.text() == "Record clicks" and button.property("recording") in (None, "false")
    rec.setChecked(True)
    assert rec.text() == "Recording" and button.property("recording") == "true"
    rec.setChecked(False)
    assert rec.text() == "Record clicks" and button.property("recording") == "false"


def test_removed_buttons_are_gone(window):
    for gone in (
        "move_up",
        "move_down",
        "delete",
        "duplicate",
        "replace_image",
        "auto_fit",
        "watermark",
        "theme",
    ):
        assert gone not in window.actions, gone


def test_toolbar_tooltips_focus_and_unique_icons(window):
    from PySide6.QtWidgets import QToolBar, QToolButton

    bar = window.findChild(QToolBar)
    for a in bar.actions():
        button = bar.widgetForAction(a)
        if isinstance(button, QToolButton):
            assert button.focusPolicy() == Qt.FocusPolicy.TabFocus, a.objectName()
            assert ": " in a.toolTip(), a.objectName()
    for spec in mw.MAIN_TOOLBAR:
        if spec.shortcut:
            assert f"({spec.shortcut})" in spec.tip
    icons_used = [s.icon for s in mw.MAIN_TOOLBAR]
    assert len(set(icons_used)) == len(icons_used)


def test_every_toolbar_button_has_an_icon(window):
    for spec in mw.MAIN_TOOLBAR:
        assert spec.icon, spec.id
        assert not window.actions[spec.id].icon().isNull(), spec.id
        assert window.actions[spec.id].toolTip()


def test_step_edits_go_through_step_flow(window):
    """The split: main_window only wires; step_flow edits the Document and refreshes the panels."""
    window.step_flow.add_image(Image.new("RGB", (50, 50)), caption="first")
    window.steps_panel.list.setCurrentRow(0)
    assert window.step_flow.current_step().caption == "first"
    window.editor.statusChanged.emit("pass")  # a panel signal reaches step_flow via connect()
    assert window.doc.steps[0].extra.get("status") == "pass"
    assert "(1 step)" in window.windowTitle()


def test_copy_image_puts_rendered_step_on_clipboard(window):
    from PySide6.QtGui import QGuiApplication

    window.step_flow.add_image(Image.new("RGB", (60, 40), "red"), caption="shot")
    window.steps_panel.list.setCurrentRow(0)
    window.steps_panel.copyImageRequested.emit()  # what Ctrl+C / the menu emit
    img = QGuiApplication.clipboard().image()
    assert (img.width(), img.height()) == (60, 40)


def test_copy_caption_puts_text_on_clipboard(window):
    from PySide6.QtGui import QGuiApplication

    window.step_flow.add_image(Image.new("RGB", (60, 40)), caption="Click Save")
    window.steps_panel.list.setCurrentRow(0)
    window.steps_panel.copyCaptionRequested.emit()
    assert QGuiApplication.clipboard().text() == "Click Save"


def test_context_menu_has_copy_and_step_commands(window):
    window.step_flow.add_image(Image.new("RGB", (60, 40)), caption="x")
    panel = window.steps_panel
    menu = panel._build_menu(panel.list.visualItemRect(panel.list.item(0)).center())
    assert [a.text() for a in menu.actions() if a.text()] == [
        "Copy image",
        "Copy caption",
        "Copy text",
        "Duplicate",
        "Replace image…",
        "Move up",
        "Move down",
        "Delete",
    ]


def test_repeat_is_disabled_until_a_region_exists(window):
    assert not window.actions["capture_repeat"].isEnabled()


def test_region_is_remembered_and_repeat_uses_it(monkeypatch, qtbot, window, qsettings):
    from snapdoc.geometry import Rect

    window.capture_flow._on_region(Image.new("RGB", (40, 30)), Rect(10, 20, 40, 30))
    assert window.actions["capture_repeat"].isEnabled()
    assert qsettings.value("capture/last_region") == "10,20,40,30"
    grabbed = []

    def grab_rect(rect):
        grabbed.append(rect)
        return Image.new("RGB", (40, 30))

    monkeypatch.setattr(capture, "grab_rect", grab_rect)
    window.capture_flow.repeat_region()
    qtbot.waitUntil(lambda: bool(grabbed))
    assert grabbed == [Rect(10, 20, 40, 30)]
    qtbot.waitUntil(lambda: not window.capture_flow.busy)


def test_remembered_region_survives_restart(qtbot, tmp_path, qsettings, fake_capture, no_dialogs):
    qsettings.setValue("capture/last_region", "1,2,30,40")
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    assert w.actions["capture_repeat"].isEnabled()


def test_preview_reports_empty_state(qtbot):
    from PySide6.QtGui import QPixmap

    from snapdoc.gui.preview import Preview

    pv = Preview()
    qtbot.addWidget(pv)
    pv.resize(600, 400)
    assert pv.is_empty()
    pv.grab()  # painting the empty state must not crash
    pm = QPixmap(50, 50)
    pm.fill()
    pv.set_pixmap(pm)
    assert not pv.is_empty()
    pv.set_pixmap(None)
    assert pv.is_empty()


def test_empty_state_clears_after_first_capture(qtbot, window):
    assert window.editor.preview.is_empty()
    window.capture_flow.start("full")
    qtbot.waitUntil(lambda: window.steps_panel.list.count() == 1, timeout=3000)
    assert not window.editor.preview.is_empty()


def _step_with_marks(window):
    from snapdoc.imaging.annotations import Box, Highlight

    window.step_flow.add_image(Image.new("RGB", (400, 300)), caption="s")
    window.steps_panel.list.setCurrentRow(0)
    sid = window.doc.steps[0].id
    window.doc.add_annotation(sid, Box(10, 10, 50, 40))
    window.doc.add_annotation(sid, Highlight(100, 100, 60, 30))
    window.editor.refresh()
    return window.doc.steps[0]


def test_select_move_is_applied_and_saved(window):
    step = _step_with_marks(window)
    window.editor.annotationMoved.emit(1, 7, -3)
    assert (step.annotations[1].x, step.annotations[1].y) == (107, 97)
    assert (step.annotations[0].x, step.annotations[0].y) == (10, 10)
    marks = _session_json(window)["steps"][0]["annotations"]
    assert len(marks) == 2 and marks[1]["x"] == 107


def test_select_delete_removes_only_that_mark(window):
    step = _step_with_marks(window)
    window.editor.annotationDeleted.emit(0)
    assert len(window.doc.steps) == 1 and len(step.annotations) == 1
    assert step.annotations[0].x == 100
    assert len(_session_json(window)["steps"][0]["annotations"]) == 1
    window.editor.annotationDeleted.emit(5)  # stale index is ignored
    assert len(step.annotations) == 1


def test_editor_gives_marks_to_select_tool(window):
    step = _step_with_marks(window)
    assert window.editor.preview._marks is step.annotations


def _select(window, index):
    """Pick the Select tool and select mark `index` (as a click would)."""
    if not window.editor.tool_buttons["select"].isChecked():
        window.editor.tool_buttons["select"].click()
    window.editor.preview.tool.selected = index
    window.editor.sync_colour_bar()


def test_swatch_restyles_selected_mark_and_saves(window):
    step = _step_with_marks(window)
    _select(window, 0)
    window.editor.colour_bar.set_colour("#1E88E5")
    assert step.annotations[0].color == "#1e88e5"
    assert step.annotations[1].color == "#FFEB3B"  # other marks untouched
    assert _session_json(window)["steps"][0]["annotations"][0]["color"] == "#1e88e5"


def test_width_applies_to_selected_mark_only(window):
    step = _step_with_marks(window)
    _select(window, 0)
    window.editor.colour_bar.width_spin.setValue(9)
    assert step.annotations[0].width == 9


def test_highlight_swatch_only_touches_highlights(window):
    step = _step_with_marks(window)
    _select(window, 0)  # a Box
    window.editor.colour_bar.set_highlight_colour("#76FF03")
    assert step.annotations[0].color == "#E53935"
    _select(window, 1)  # the Highlight
    window.editor.colour_bar.set_highlight_colour("#76FF03")
    assert step.annotations[1].color == "#76ff03"


def test_nothing_selected_only_changes_the_next_mark(window):
    step = _step_with_marks(window)
    window.editor.colour_bar.set_colour("#1E88E5")
    assert [m.color for m in step.annotations] == ["#E53935", "#FFEB3B"]
    assert window.editor.style_.color == "#1e88e5"  # new marks use the bar's colour


def test_bar_shows_selected_mark_then_returns_to_style(window):
    _step_with_marks(window)
    bar = window.editor.colour_bar
    _select(window, 0)
    assert bar.colour_buttons["#e53935"].isChecked() and bar.width_spin.value() == 4
    _select(window, 1)  # a Highlight has no width
    assert not bar.width_spin.isEnabled()
    window.editor.preview.tool.selected = None
    window.editor.sync_colour_bar()
    assert bar.width_spin.isEnabled()


def test_duplicate_and_replace_actions(window, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog

    window.step_flow.add_image(Image.new("RGB", (50, 50)), caption="first")
    window.steps_panel.list.setCurrentRow(0)
    window.steps_panel.duplicateRequested.emit()
    assert [s.caption for s in window.doc.steps] == ["first", "first"]
    assert window.step_flow.current_step().id == window.doc.steps[1].id
    png = tmp_path / "new.png"
    Image.new("RGB", (20, 20), "red").save(png)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(png), ""))
    window.steps_panel.replaceRequested.emit()
    assert Image.open(window.doc.steps[1].image_path).size == (20, 20)
    assert window.doc.steps[1].caption == "first"


def test_auto_fit_sets_resize_only_on_wide_steps(window, monkeypatch):
    from PySide6.QtWidgets import QInputDialog

    from snapdoc.imaging.operations import Crop, Resize

    flow = window.step_flow
    flow.add_image(Image.new("RGB", (2000, 100)), caption="wide")
    flow.add_image(Image.new("RGB", (800, 100)), caption="narrow")
    flow.add_image(Image.new("RGB", (3000, 100)), caption="has resize")
    wide, narrow, has = window.doc.steps
    window.doc.set_operations(has.id, [Resize(max_width=2500, max_height=50)])
    sizes = {s.id: Image.open(s.image_path).size for s in window.doc.steps}
    seen = {}

    def fake_get_int(parent, title, label, value, *a, **k):
        seen["default"] = value
        return 1280, True

    monkeypatch.setattr(QInputDialog, "getInt", fake_get_int)
    window.steps_panel.autoFitRequested.emit()
    assert seen["default"] == 1280
    assert wide.operations == [Resize(max_width=1280)]
    assert narrow.operations == []
    assert has.operations == [Resize(max_width=1280, max_height=50)]  # reused, not doubled
    assert {s.id: Image.open(s.image_path).size for s in window.doc.steps} == sizes  # originals untouched
    assert flow.current_step() is None or flow.current_step().id in sizes

    wide_crop = window.doc.add_image(Image.new("RGB", (2000, 100)))
    window.doc.set_operations(wide_crop.id, [Crop(x=0, y=0, w=500, h=50)])
    flow.auto_fit_width(1280)
    assert wide_crop.operations == [Crop(x=0, y=0, w=500, h=50)]  # cropped to 500 wide: already fits


def test_auto_fit_cancel_changes_nothing(window, monkeypatch):
    from PySide6.QtWidgets import QInputDialog

    window.step_flow.add_image(Image.new("RGB", (2000, 100)))
    monkeypatch.setattr(QInputDialog, "getInt", lambda *a, **k: (640, False))
    window.steps_panel.autoFitRequested.emit()
    assert window.doc.steps[0].operations == []


def test_report_defaults_survive_restart(qtbot, tmp_path, qsettings, no_dialogs, monkeypatch):
    from snapdoc.gui import main_window as mw

    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    w.header.f_tester.setText("Ann")
    w.header.f_env.setText("Chrome 131")

    def tweak(d):
        d.form.f_header.setText("Acme QA")
        d.form.f_footer.setText("Confidential")
        d.form.f_title.setText("Run 1")
        d.form.f_wm_on.setChecked(True)
        d.form.f_wm_text.setText("SECRET")

    _tweak_dialog(monkeypatch, tweak)
    w.report_settings_item.trigger()
    w.sessions.save()
    assert qsettings.value("report_defaults/tester") == "Ann"
    for key in ("title", "watermark_text", "watermark_on"):
        assert qsettings.value(f"report_defaults/{key}") is None

    qsettings.remove("last_session")  # "restart" with no session to reopen
    again = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(again)
    s = again.doc.settings
    assert (s.tester, s.environment, s.header_text, s.footer_text) == (
        "Ann",
        "Chrome 131",
        "Acme QA",
        "Confidential",
    )
    assert s.title != "Run 1" and s.watermark_text != "SECRET" and not s.watermark_on


def test_three_panes_editor_in_the_middle(qtbot, window):
    window.resize(1280, 800)
    window.show()
    qtbot.waitExposed(window)
    split = window.splitter
    assert (
        split.count() == 3 and split.widget(1) is window.editor and split.widget(2) is window.editor.details
    )
    # 1280 px = step list 300 + details panel 320 + the rest for the screenshot area (card 108)
    assert window.editor.width() >= 640


def test_report_settings_item_opens_options(window, monkeypatch):
    saved = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **k: saved.append(a) or ("", ""))
    more = window.actions["more"].menu()
    item = next(a for a in more.actions() if a.text() == "Report settings\u2026")
    _tweak_dialog(monkeypatch, lambda d: d.form.f_cover.setChecked(True))
    item.trigger()
    assert window.doc.settings.cover_page
    assert saved == []  # nothing was exported
    _tweak_dialog(monkeypatch, lambda d: d.form.f_toc.setChecked(True), accept=False)
    item.trigger()
    assert not window.doc.settings.table_of_contents


def test_old_session_fills_strip(qtbot, tmp_path, qsettings, no_dialogs):
    from snapdoc.model import ReportSettings

    w = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(w)
    w.doc.settings = ReportSettings(
        title="T", test_case_id="TC-9", tester="Ann", environment="Win11", footer_text="F", cover_page=True
    )
    w._show_document()
    got = (w.header.f_case.text(), w.header.f_tester.text(), w.header.f_env.text())
    assert got == ("TC-9", "Ann", "Win11")
    dlg = export_dialog.ExportDialog(w.doc.settings, w.templates)
    qtbot.addWidget(dlg)
    assert dlg.form.f_footer.text() == "F" and dlg.form.f_cover.isChecked()


def test_more_menu_has_shortcuts(window):
    more = window.actions["more"].menu()
    item = next(a for a in more.actions() if a.text() == "Shortcuts\u2026")
    item.trigger()
    dlg = window.shortcuts_dialog
    dlg.preset.setCurrentIndex(dlg.preset.findData("printscreen"))
    dlg._on_preset(dlg.preset.currentIndex())
    dlg.save_btn.click()
    assert window.actions["capture_region"].toolTip().endswith("(Shift+Print)")
    assert window.qs.value("hotkeys/full") == "Print"
    assert window.capture_flow.key_text("region") == "Shift+Print"


# ---------- hotkey captures are captioned from the focused control (card 114) ----------
def _emit_capture(window, element):
    window.capture_flow.captured.emit(Image.new("RGB", (40, 30), "white"), element)
    return window.doc.steps[-1]


def test_hotkey_capture_caption_from_focus(window):
    from snapdoc.ui_element import ElementInfo

    step = _emit_capture(window, ElementInfo("Size", "drop-down"))
    assert step.caption == "Open the “Size” drop-down"
    assert step.extra["caption_source"] == {"kind": "drop-down", "name": "Size"}


def test_no_focus_gives_empty_caption(window):
    step = _emit_capture(window, None)
    assert step.caption == "" and "caption_source" not in step.extra


def test_auto_caption_off_no_source(window):
    from snapdoc.ui_element import ElementInfo

    window.qs.setValue("auto_caption", False)
    step = _emit_capture(window, ElementInfo("Size", "drop-down"))
    assert step.caption == "" and "caption_source" not in step.extra


def test_quick_card_after_capture(window):
    from snapdoc.ui_element import ElementInfo

    _emit_capture(window, ElementInfo("Size", "drop-down"))
    assert window.quick_card is not None and window.quick_card.isVisible()


def test_captions_from_clicks_toggle_saved(qtbot, tmp_path, qsettings, window):
    assert window.captions_from_clicks_item.isChecked()  # on by default
    assert "click" in window.captions_from_clicks_item.toolTip()
    window.captions_from_clicks_item.setChecked(False)
    assert qsettings.value("auto_caption", True, type=bool) is False
    again = mw.MainWindow(base_dir=tmp_path, qsettings=qsettings, global_hotkeys=False)
    qtbot.addWidget(again)
    assert not again.captions_from_clicks_item.isChecked()
