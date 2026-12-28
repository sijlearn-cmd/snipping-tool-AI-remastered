"""The main SnapDoc window. It only *connects* the parts; each part lives in its own file:

    toolbar buttons      gui/actions.py   (MAIN_TOOLBAR below), gui/icons.py
    capture + hotkeys    gui/capture_flow.py
    step edits           gui/step_flow.py  (add/import/move/delete, caption, status, notes, marks)
    step list (left)     gui/step_list.py
    preview + tools      gui/step_editor.py, gui/preview.py, gui/tools.py
    details panel (right) gui/step_details.py (caption, result, notes; hosts gui/report_header.py)
    new/open/autosave    gui/session_controller.py
    export dialog        gui/export_flow.py
    colour theme         gui/theme.py
    data + rules         snapdoc/document.py (Qt-free)

Flow: a panel emits a signal -> a method here changes the Document -> panels are refreshed -> autosave.
"""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtGui import QActionGroup
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QMainWindow,
    QSpinBox,
    QSplitter,
    QToolBar,
)

from snapdoc import APP_NAME, capture, session
from snapdoc.document import Document
from snapdoc.export import templates
from snapdoc.gui import icons, quick_card, redaction_wiring, step_details, theme
from snapdoc.gui.actions import ActionSpec, build_toolbar, retint
from snapdoc.gui.capture_flow import CaptureFlow
from snapdoc.gui.export_flow import (
    FORMAT_LABELS,
    SizeNotice,
    last_format,
    run_export,
    size_message,
)
from snapdoc.gui.mini_bar import MiniBar
from snapdoc.gui.quality_menu import QualityMenu
from snapdoc.gui.recorder_flow import RecorderFlow
from snapdoc.gui.report_header import ReportHeader
from snapdoc.gui.session_controller import SessionController
from snapdoc.gui.shortcuts_dialog import ShortcutsDialog
from snapdoc.gui.step_editor import StepEditor
from snapdoc.gui.step_flow import StepFlow
from snapdoc.gui.step_list import StepListPanel

# toolbar button id -> (hotkeys action, tooltip with {} where the saved key goes)
KEY_TIPS = {
    "capture_region": ("region", "Region: capture part of the screen ({})"),
    "capture_full": ("full", "Full screen: capture the whole screen ({})"),
    "capture_window": ("window", "Window: capture the front window ({}, Windows)"),
    "capture_repeat": ("repeat_region", "Repeat: capture the same area as the last region again ({})"),
    "record": ("record", "Record: capture every click as a step ({} to start or stop)"),
}

# the modes the New capture button can repeat: saved mode -> (action id, key in the hotkeys settings)
CAPTURE_MODES = {
    "region": ("capture_region", "region", "Region"),
    "window": ("capture_window", "window", "Window"),
    "full": ("capture_full", "full", "Full screen"),
}
LAST_MODE_KEY = "capture/last_mode"
DEFAULT_MODE = "region"

KEY_TIP_TEMPLATES = {
    "capture_region": "Region: capture part of the screen (F10)",
    "capture_window": "Window: capture the front window (F11, Windows)",
    "capture_full": "Full screen: capture the whole screen (F9)",
    "capture_repeat": "Repeat: capture the same area as the last region again (Shift+F10)",
}

MAIN_TOOLBAR = [
    ActionSpec(
        "new_capture",
        "New capture",
        "New capture: Region (F10)",
        icon="capture-options",
        group="capture",
        split=True,
        menu=("capture_region", "capture_window", "capture_full", "capture_repeat", "-", "delay", "monitor"),
    ),
    ActionSpec(
        "record",
        "Record clicks",
        "Record: capture every click as a step (F8 to start or stop)",
        icon="record",
        checkable=True,
        group="capture",
    ),
    ActionSpec("import", "Import", "Import: add existing screenshots", icon="import", group="add"),
    ActionSpec(
        "export",
        "Export report",
        "Export: save a report in your last format; use the arrow to pick another",
        icon="export",
        group="export",
        align_right=True,
        split=True,
        accent=True,
        menu=("export_docx", "export_pdf", "export_html", "export_md", "export_json"),
    ),
    ActionSpec(
        "more",
        "More",
        "More: new or open a session, change the theme",
        icon="more",
        group="more",
        align_right=True,
        text_beside=False,
        menu=("new_session", "open_session", "mini", "-"),
    ),
    # the four capture modes live in the New capture menu (same ids, so hotkeys and the mini bar work)
    ActionSpec("capture_region", "Region", KEY_TIP_TEMPLATES["capture_region"], icon="capture-region"),
    ActionSpec("capture_window", "Window", KEY_TIP_TEMPLATES["capture_window"], icon="capture-window"),
    ActionSpec("capture_full", "Full screen", KEY_TIP_TEMPLATES["capture_full"], icon="capture-full"),
    ActionSpec("capture_repeat", "Repeat last region", KEY_TIP_TEMPLATES["capture_repeat"], icon="repeat"),
    # the next two live in the "more" menu, not on the bar
    # the export formats live in the Export drop-down
    ActionSpec("export_docx", "Word", "Word: export a Word report", icon="word"),
    ActionSpec("export_pdf", "PDF", "PDF: export a PDF report", icon="pdf"),
    ActionSpec("export_html", "HTML", "HTML: export one web page", icon="html"),
    ActionSpec("export_md", "Markdown", "Markdown: export .md plus an images folder", icon="markdown"),
    ActionSpec("export_json", "JSON", "JSON: export .json plus an images folder", icon="json"),
    ActionSpec("new_session", "New session", "New session: start a new session", icon="new"),
    ActionSpec("open_session", "Open session…", "Open session: open a saved session", icon="open"),
    ActionSpec("mini", "Mini mode", "Mini mode: fold SnapDoc into a slim floating capture bar", icon="mini"),
]


class MainWindow(QMainWindow):
    def __init__(
        self, base_dir: Path | None = None, qsettings: QSettings | None = None, global_hotkeys: bool = True
    ):
        """The arguments let tests use a temporary folder and skip system-wide hotkeys."""
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1280, 800)
        self.base_dir = Path(base_dir) if base_dir else session.default_base_dir()
        self.qs = qsettings or QSettings(APP_NAME, APP_NAME)
        self.templates = templates.available(self.base_dir / "templates")
        self.sessions = SessionController(self, self.base_dir, self.qs)
        self.sessions.opened.connect(self._show_document)
        self.sessions.status.connect(self._status)

        self._build_capture_controls()
        self.capture_flow = CaptureFlow(self, self.delay.value, self.monitor.currentData, self.qs)
        self.step_flow = StepFlow(self)
        self.capture_flow.captured.connect(self.step_flow.on_captured)
        quick_card.connect(self)  # after on_captured, so the new step exists
        self.capture_flow.status.connect(self._status)
        self.recorder_flow = RecorderFlow(self)
        self.recorder_flow.status.connect(self._status)
        self.recorder_flow.toggled.connect(lambda on: quick_card.close_open(self) if on else None)
        self._build_toolbar()
        self._build_body()
        self.capture_flow.setup_hotkeys(global_hotkeys)
        self.recorder_flow.setup_hotkey(global_hotkeys)
        self._refresh_key_tips()
        self.sessions.start()

    @property
    def doc(self) -> Document:
        return self.sessions.doc

    def _status(self, message: str) -> None:
        self.statusBar().showMessage(message, 8000)

    # ---------- building the window ----------
    def _handlers(self) -> dict:
        return {
            "new_capture": self.new_capture,
            "capture_full": lambda: self._capture_mode("full"),
            "capture_region": lambda: self._capture_mode("region"),
            "capture_repeat": self.capture_flow.repeat_region,
            "capture_window": lambda: self._capture_mode("window"),
            "record": lambda on: self.recorder_flow.start() if on else self.recorder_flow.stop(),
            "import": lambda: self.step_flow.import_images(),
            "export": lambda: self.export(last_format(self.qs)),
            "export_docx": lambda: self.export("docx"),
            "export_pdf": lambda: self.export("pdf"),
            "export_html": lambda: self.export("html"),
            "export_md": lambda: self.export("md"),
            "export_json": lambda: self.export("json"),
            "new_session": self.sessions.confirm_new,
            "open_session": self.sessions.open_dialog,
            "mini": self.enter_mini,
        }

    def last_mode(self) -> str:
        """The mode the New capture button repeats; an unknown saved value means Region."""
        mode = str(self.qs.value(LAST_MODE_KEY, DEFAULT_MODE))
        return mode if mode in CAPTURE_MODES else DEFAULT_MODE

    def _capture_mode(self, mode: str) -> None:
        """Start a capture from a menu item and remember it for the main button."""
        self.qs.setValue(LAST_MODE_KEY, mode)
        self._refresh_new_capture_tip()
        self.capture_flow.start(mode)

    def new_capture(self) -> None:
        """The New capture button's main click: the last mode used (Region the first time)."""
        self._capture_mode(self.last_mode())

    def _refresh_new_capture_tip(self) -> None:
        _action_id, key_action, label = CAPTURE_MODES[self.last_mode()]
        key = self.capture_flow.key_text(key_action)
        self.actions["new_capture"].setToolTip(f"New capture: {label} ({key})")

    def _build_capture_controls(self):
        self.delay = QSpinBox()
        self.delay.setRange(0, 10)
        self.delay.setSuffix(" s")
        self.delay.setPrefix("Delay ")
        self.delay.setToolTip("Wait before capturing (e.g. to open a menu)")
        self.monitor = QComboBox()
        self.monitor.addItem("All screens", 0)
        for i in range(1, capture.monitor_count() + 1):
            self.monitor.addItem(f"Screen {i}", i)
        if self.monitor.count() > 1:
            self.monitor.setCurrentIndex(1)
        self.monitor.setToolTip("Which screen 'Full Screen' captures")

    def _build_toolbar(self):
        tb = QToolBar("Main")
        tb.setMovable(False)
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        tb.setIconSize(QSize(20, 20))
        self.addToolBar(tb)
        # Qt's right-click menu lists "Main" as a tick box; un-ticking it hides the toolbar for good.
        tb.toggleViewAction().setVisible(False)
        self.actions = build_toolbar(
            tb,
            self,
            MAIN_TOOLBAR,
            self._handlers(),
            {"delay": self.delay, "monitor": self.monitor},
            self._icon_color(),
        )
        self._build_theme_menu()
        self._update_export_label()
        self._refresh_new_capture_tip()
        self._style_export_button()
        repeat = self.actions["capture_repeat"]
        repeat.setEnabled(self.capture_flow.last_region() is not None)
        self.capture_flow.region_remembered.connect(lambda: repeat.setEnabled(True))
        self.record_button = tb.widgetForAction(self.actions["record"])
        self.record_button.setProperty("recording", "false")
        self.actions["record"].toggled.connect(self._on_record_toggled)
        self.recorder_flow.toggled.connect(self.actions["record"].setChecked)  # F8 and refusals
        self._style_record_button()
        self._build_mini_bar()

    def _build_mini_bar(self) -> None:
        """The floating bar (gui/mini_bar.py). Capture starts go through `_start_capture` so the bar
        hides itself for the grab (also for hotkeys) and the main window stays hidden afterwards."""
        self.mini_bar = MiniBar(self, self._handlers(), self.actions["record"], self.qs)
        original = self.capture_flow.start

        def start(mode: str, from_hotkey: bool = False) -> None:
            if self.mini_bar.active and not self.capture_flow.busy:
                self.mini_bar.hide_for_capture()
            original(mode, from_hotkey)
            if self.mini_bar.active and not self.capture_flow.busy:
                self.mini_bar.schedule_reassert()  # refused early: nothing else will bring the bar back

        self.capture_flow.start = start  # type: ignore[method-assign]

    def enter_mini(self) -> None:
        self.mini_bar.set_steps(len(self.doc.steps))
        self.mini_bar.enter()

    def leave_mini(self) -> None:
        self.mini_bar.leave()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        if self.mini_bar.active:  # a capture put the window back: stay in mini mode
            self.mini_bar.schedule_reassert()

    def _build_theme_menu(self) -> None:
        """Theme > Light / Dark / System radio items, built from theme.THEMES, inside the More menu."""
        self.theme_menu = self.actions["more"].menu().addMenu("Theme")
        self.theme_menu.menuAction().setIcon(icons.icon("theme", self._icon_color()))
        group = QActionGroup(self.theme_menu)
        current = theme.saved_theme(self.qs)
        for name in theme.THEMES:
            a = self.theme_menu.addAction(theme.display_name(name))
            a.setCheckable(True)
            a.setActionGroup(group)
            a.setChecked(name == current)
            a.toggled.connect(lambda on, n=name: self._set_theme(n) if on else None)

    def _build_settings_menu_item(self) -> None:
        """More > Report settings…: the Export dialog's options, without exporting."""
        item = self.actions["more"].menu().addAction("Report settings\u2026")
        item.triggered.connect(self._open_report_settings)
        self.report_settings_item = item
        qc = self.actions["more"].menu().addAction("Show quick card after capture")
        qc.setCheckable(True)
        qc.setChecked(quick_card.enabled(self.qs))
        qc.toggled.connect(lambda on: self.qs.setValue(quick_card.SETTING_KEY, on))
        self.quick_card_item = qc
        cc = self.actions["more"].menu().addAction("Captions from clicks")
        cc.setCheckable(True)
        cc.setToolTip("Write each step's caption from the control you clicked (Windows)")
        cc.setChecked(self.qs.value("auto_caption", True, type=bool))
        cc.toggled.connect(lambda on: self.qs.setValue("auto_caption", on))
        self.captions_from_clicks_item = cc
        sc = self.actions["more"].menu().addAction("Shortcuts\u2026")
        sc.triggered.connect(self._open_shortcuts)
        self.shortcuts_item = sc

    def _remember_details_width(self, *_args) -> None:
        """Dragging the splitter saves the panel's width, so it reopens the same size."""
        self.qs.setValue(step_details.WIDTH_KEY, self.editor.details.width())

    def _open_report_settings(self) -> None:
        """Show the Export dialog to edit the report options; OK saves them, Cancel changes nothing."""
        from snapdoc.gui.export_dialog import ExportDialog  # lazy: export_dialog imports export_flow

        dialog = ExportDialog(self.doc.settings, self.templates, last_format(self.qs), self)
        if not dialog.exec():
            return
        choice = dialog.choice()
        if choice is None:
            return
        for f in fields(choice[1]):  # update in place: other code holds this settings object
            setattr(self.doc.settings, f.name, getattr(choice[1], f.name))
        self._after_export_dialog()

    def _open_shortcuts(self) -> None:
        """More > Shortcuts…: change the capture keys; the toolbar tips follow the saved keys."""
        self.shortcuts_dialog = ShortcutsDialog(self.capture_flow, self.recorder_flow, self.qs, self)
        self.shortcuts_dialog.applied.connect(self._refresh_key_tips)
        self.shortcuts_dialog.exec()

    def _refresh_key_tips(self) -> None:
        """Put the keys now in use into the capture buttons' tooltips."""
        for action_id, (key_action, template) in KEY_TIPS.items():
            key = (
                self.recorder_flow.key_text()
                if key_action == "record"
                else self.capture_flow.key_text(key_action)
            )
            self.actions[action_id].setToolTip(template.format(key))
        self._refresh_new_capture_tip()

    def _icon_color(self) -> str:
        return theme.tokens(theme.saved_theme(self.qs))["text"]

    def _set_theme(self, name: str) -> None:
        self.qs.setValue(theme.SETTINGS_KEY, name)
        app = QApplication.instance()
        if isinstance(app, QApplication):
            theme.apply_theme(app, name)
        retint(self.actions, MAIN_TOOLBAR, self._icon_color())
        self.theme_menu.menuAction().setIcon(icons.icon("theme", self._icon_color()))
        self.steps_panel.retint()
        self._style_record_button()
        self._style_export_button()
        self.mini_bar.retint()

    def _on_record_toggled(self, on: bool) -> None:
        self.actions["record"].setText("Recording" if on else "Record clicks")
        self.record_button.setProperty("recording", "true" if on else "false")
        self._style_record_button()

    def _style_export_button(self) -> None:
        """The accent fill of the one primary button; a widget style sheet because it follows the theme."""
        t = theme.current_tokens()
        button = self.findChild(QToolBar).widgetForAction(self.actions["export"])
        button.setStyleSheet(
            f'QToolButton[accent="true"] {{ background: {t["accent_fill"]}; color: {t["on_accent"]};'
            f" border: 1px solid {t['accent_fill']}; }}"
            f' QToolButton[accent="true"]:hover {{ background: {t["accent_fill_hover"]}; }}'
            f' QToolButton[accent="true"]:pressed {{ background: {t["accent_fill_pressed"]}; }}'
        )

    def _style_record_button(self) -> None:
        """The recording look (danger_subtle); a widget style sheet because it follows the current theme."""
        t = theme.current_tokens()
        self.record_button.setStyleSheet(
            f'QToolButton[recording="true"] {{ background: {t["danger_subtle"]}; color: {t["danger"]};'
            f" border: 1px solid {t['danger']}; }}"
        )
        style = self.record_button.style()
        style.unpolish(self.record_button)
        style.polish(self.record_button)

    def _build_body(self):
        self.steps_panel = StepListPanel()
        self.editor = StepEditor()
        self.editor.details.source_lookup = lambda: (
            self.doc.caption_source(self.editor.step.id) if self.editor.step else None
        )
        self.step_flow.connect()
        redaction_wiring.connect(self)
        self.steps_panel.duplicateRequested.connect(self.step_flow.duplicate_selected)
        self.steps_panel.replaceRequested.connect(self.step_flow.replace_selected_image)
        self.steps_panel.moveRequested.connect(self.step_flow.move_selected)
        self.steps_panel.autoFitRequested.connect(self.step_flow.auto_fit)
        self.header = ReportHeader(self.templates)
        self.header.changed.connect(self._on_settings_changed)
        self.quality_menu = QualityMenu(
            self.actions["export"].menu(),
            lambda: self.doc.steps,
            lambda: self.doc.settings.image_quality,
            self.set_image_quality,
        )
        details = self.editor.details  # caption, result, notes and the report fields (card 108)
        details.set_report_header(self.header)
        details.editReportRequested.connect(self._open_report_settings)
        split = QSplitter(Qt.Horizontal)
        for w in (self.steps_panel, self.editor, details):
            split.addWidget(w)
        split.setCollapsible(0, False)  # the step list can't be dragged to 0 px
        split.setCollapsible(2, False)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)  # the screenshot area takes all spare room
        split.setStretchFactor(2, 0)
        panel = step_details.usable_width(self.qs.value(step_details.WIDTH_KEY), self.width())
        split.setSizes([300, self.width() - 300 - panel, panel])
        split.splitterMoved.connect(self._remember_details_width)
        self.splitter = split
        self.setCentralWidget(split)
        self._build_settings_menu_item()
        self.size_notice = SizeNotice()
        self.size_notice.reexportRequested.connect(self._reexport_at_standard)
        self.statusBar().addPermanentWidget(self.size_notice)
        self._last_export: tuple[str, str] | None = None  # (kind, path) for the notice's button

    # ---------- steps (see step_flow.py) ----------
    def add_image(self, img: Image.Image, caption: str = "") -> None:
        self.step_flow.add_image(img, caption)

    def move_selected(self, delta: int) -> None:
        self.step_flow.move_selected(delta)

    def steps_panel_delete(self) -> None:
        self.steps_panel.request_delete()

    # ---------- settings ----------
    def _on_settings_changed(self) -> None:
        s = self.doc.settings
        self.editor.set_watermark(s.watermark_text if s.watermark_on else None)
        self.update_title()
        self.schedule_save()

    def set_image_quality(self, quality_id: str) -> None:
        """Export > Quality: write the choice into the document, then refresh the strip's copy."""
        self.doc.settings.image_quality = quality_id
        self.header.set_settings(self.doc.settings)  # the form re-reads every field on its next edit
        self._on_settings_changed()

    def _show_document(self, _doc=None) -> None:
        self.header.set_settings(self.doc.settings)
        self._on_settings_changed()
        self.sessions.cancel_pending()  # showing a document is not an edit
        self.step_flow.refresh()

    # ---------- sessions (see session_controller.py) ----------
    def new_session(self):
        self.sessions.new()

    def load_session(self, folder: Path):
        self.sessions.load(folder)

    def schedule_save(self):
        self.sessions.schedule_save()

    def flush_save(self):
        self.sessions.flush()

    def save_session(self):
        self.sessions.save()

    def update_title(self):
        n = len(self.doc.steps) if self.doc else 0
        self.mini_bar.set_steps(n)
        title = self.doc.settings.title if self.doc else ""
        self.setWindowTitle(f"{APP_NAME} — {title or 'Untitled'}  ({n} step{'s' if n != 1 else ''})")

    # ---------- export (see export_flow.py) ----------
    def export(self, kind: str):
        template = self.templates.get(self.doc.settings.template, templates.STANDARD)
        path = run_export(
            self,
            self.doc,
            kind,
            template,
            self.qs,
            self.base_dir,
            templates=self.templates,
            on_settings_changed=self._after_export_dialog,
        )
        if path:
            kind = last_format(self.qs)  # run_export remembers the format picked in the dialog
            self._update_export_label()
            self._show_export_size(kind, path)

    def _after_export_dialog(self) -> None:
        """The Export dialog changed doc.settings: bring the strip and watermark along."""
        self.header.set_settings(self.doc.settings)
        self._on_settings_changed()

    def _show_export_size(self, kind: str, path: str) -> None:
        quality = self.doc.settings.image_quality
        self._last_export = (kind, path)
        self._status(size_message(path, kind, quality))
        self.size_notice.show_for(path, kind, quality)

    def _reexport_at_standard(self) -> None:
        if not self._last_export:
            return
        kind, path = self._last_export
        self.set_image_quality("standard")
        self.size_notice.hide()
        template = self.templates.get(self.doc.settings.template, templates.STANDARD)
        if run_export(self, self.doc, kind, template, self.qs, self.base_dir, path=path):
            self._show_export_size(kind, path)

    def _update_export_label(self) -> None:
        label = FORMAT_LABELS[last_format(self.qs)]
        self.actions["export"].setToolTip(
            f"Export report: save a {label} report; use the arrow to pick another format"
        )

    def closeEvent(self, e):
        self.mini_bar.active = False
        self.mini_bar.close()
        self.save_session()  # also covers a pending (debounced) autosave
        self.capture_flow.stop_hotkeys()
        self.recorder_flow.shutdown()
        super().closeEvent(e)
