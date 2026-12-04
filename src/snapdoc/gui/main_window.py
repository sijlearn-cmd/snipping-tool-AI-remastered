"""The main SnapDoc window. It only *connects* the parts; each part lives in its own file:

    toolbar buttons      gui/actions.py   (MAIN_TOOLBAR below), gui/icons.py
    capture + hotkeys    gui/capture_flow.py
    step edits           gui/step_flow.py  (add/import/move/delete, caption, status, notes, marks)
    step list (left)     gui/step_list.py
    preview + tools      gui/step_editor.py, gui/preview.py, gui/tools.py
    settings (right)     gui/settings_panel.py
    new/open/autosave    gui/session_controller.py
    export dialog        gui/export_flow.py
    colour theme         gui/theme.py
    data + rules         snapdoc/document.py (Qt-free)

Flow: a panel emits a signal -> a method here changes the Document -> panels are refreshed -> autosave.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtWidgets import QComboBox, QMainWindow, QSpinBox, QSplitter, QToolBar

from snapdoc import APP_NAME, capture, session
from snapdoc.document import Document
from snapdoc.export import templates
from snapdoc.gui import theme
from snapdoc.gui.actions import ActionSpec, build_toolbar, retint
from snapdoc.gui.capture_flow import CaptureFlow
from snapdoc.gui.export_flow import run_export
from snapdoc.gui.recorder_flow import RecorderFlow
from snapdoc.gui.session_controller import SessionController
from snapdoc.gui.settings_panel import SettingsPanel
from snapdoc.gui.step_editor import StepEditor
from snapdoc.gui.step_flow import StepFlow
from snapdoc.gui.step_list import StepListPanel

MAIN_TOOLBAR = [
    ActionSpec("capture_full", "Full Screen", "Capture the whole screen (F9)", icon="capture-full"),
    ActionSpec("capture_region", "Region", "Capture part of the screen (F10)", icon="capture-region"),
    ActionSpec(
        "capture_repeat",
        "Repeat",
        "Capture the same area as the last region again (Shift+F10)",
        icon="repeat",
    ),
    ActionSpec("capture_window", "Window", "Capture the front window (F11, Windows)", icon="capture-window"),
    ActionSpec(
        "record",
        "Record",
        "Capture every click as a step (F8 to start/stop)",
        icon="record",
        checkable=True,
    ),
    ActionSpec("import", "Import", "Add existing screenshots", icon="import", separator_before=True),
    ActionSpec("duplicate", "Duplicate", "Copy the selected step just below it", icon="duplicate"),
    ActionSpec(
        "replace_image", "Replace", "Replace the selected step's screenshot from a file", icon="replace"
    ),
    ActionSpec(
        "auto_fit",
        "Auto-fit",
        "Shrink every screenshot wider than a chosen width (originals are kept)",
        icon="auto-fit",
    ),
    ActionSpec("move_up", "Up", "Move the selected step up", icon="up", separator_before=True),
    ActionSpec("move_down", "Down", "Move the selected step down", icon="down"),
    ActionSpec("delete", "Delete", "Remove selected step(s) (Del)", icon="delete"),
    ActionSpec("watermark", "Watermark: OFF", icon="watermark", checkable=True, separator_before=True),
    ActionSpec("export_docx", "Word", "Export a Word report", icon="word", separator_before=True),
    ActionSpec("export_pdf", "PDF", "Export a PDF report", icon="pdf"),
    ActionSpec("export_html", "HTML", "Export one web page", icon="html"),
    ActionSpec("export_md", "Markdown", "Export .md plus images folder", icon="markdown"),
    ActionSpec("export_json", "JSON", "Export .json plus images folder", icon="json"),
    ActionSpec("new_session", "New", "Start a new session", icon="new", separator_before=True),
    ActionSpec("open_session", "Open", "Open a saved session", icon="open"),
    ActionSpec("theme", "Theme", "Switch Light / Dark / System", icon="theme", separator_before=True),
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
        self.capture_flow.status.connect(self._status)
        self.recorder_flow = RecorderFlow(self)
        self.recorder_flow.status.connect(self._status)
        self._build_toolbar()
        self._build_body()
        self.capture_flow.setup_hotkeys(global_hotkeys)
        self.recorder_flow.setup_hotkey(global_hotkeys)
        self.sessions.start()

    @property
    def doc(self) -> Document:
        return self.sessions.doc

    def _status(self, message: str) -> None:
        self.statusBar().showMessage(message, 8000)

    # ---------- building the window ----------
    def _handlers(self) -> dict:
        return {
            "capture_full": lambda: self.capture_flow.start("full"),
            "capture_region": lambda: self.capture_flow.start("region"),
            "capture_repeat": self.capture_flow.repeat_region,
            "capture_window": lambda: self.capture_flow.start("window"),
            "record": lambda on: self.recorder_flow.start() if on else self.recorder_flow.stop(),
            "import": lambda: self.step_flow.import_images(),
            "duplicate": lambda: self.step_flow.duplicate_selected(),
            "replace_image": lambda: self.step_flow.replace_selected_image(),
            "auto_fit": lambda: self.step_flow.auto_fit(),
            "move_up": lambda: self.move_selected(-1),
            "move_down": lambda: self.move_selected(1),
            "delete": self.steps_panel_delete,
            "watermark": self._on_watermark_toggled,
            "export_docx": lambda: self.export("docx"),
            "export_pdf": lambda: self.export("pdf"),
            "export_html": lambda: self.export("html"),
            "export_md": lambda: self.export("md"),
            "export_json": lambda: self.export("json"),
            "new_session": self.sessions.confirm_new,
            "open_session": self.sessions.open_dialog,
            "theme": self._cycle_theme,
        }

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
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        tb.setIconSize(QSize(28, 28))
        self.addToolBar(tb)
        self.actions = build_toolbar(
            tb, self, MAIN_TOOLBAR, self._handlers(), {"capture_window": self.delay}, self._icon_color()
        )
        tb.insertWidget(self.actions["import"], self.monitor)
        repeat = self.actions["capture_repeat"]
        repeat.setEnabled(self.capture_flow.last_region() is not None)
        self.capture_flow.region_remembered.connect(lambda: repeat.setEnabled(True))
        self.actions["theme"].setText(theme.label(theme.saved_theme(self.qs)))
        self.recorder_flow.toggled.connect(self.actions["record"].setChecked)  # F8 and refusals

    def _icon_color(self) -> str:
        return theme.tokens(theme.saved_theme(self.qs))["text"]

    def _cycle_theme(self) -> None:
        self.actions["theme"].setText(theme.cycle_theme(self.qs))
        retint(self.actions, MAIN_TOOLBAR, self._icon_color())

    def _build_body(self):
        self.steps_panel = StepListPanel()
        self.editor = StepEditor()
        self.step_flow.connect()
        self.steps_panel.duplicateRequested.connect(self.step_flow.duplicate_selected)
        self.steps_panel.replaceRequested.connect(self.step_flow.replace_selected_image)
        self.steps_panel.moveRequested.connect(self.step_flow.move_selected)
        self.steps_panel.autoFitRequested.connect(self.step_flow.auto_fit)
        self.settings_panel = SettingsPanel(self.templates)
        self.settings_panel.changed.connect(self._on_settings_changed)
        split = QSplitter(Qt.Horizontal)
        for w in (self.steps_panel, self.editor, self.settings_panel):
            split.addWidget(w)
        split.setSizes([300, 680, 320])
        self.setCentralWidget(split)
        self.statusBar()

    # ---------- steps (see step_flow.py) ----------
    def add_image(self, img: Image.Image, caption: str = "") -> None:
        self.step_flow.add_image(img, caption)

    def move_selected(self, delta: int) -> None:
        self.step_flow.move_selected(delta)

    def steps_panel_delete(self) -> None:
        self.steps_panel.request_delete()

    # ---------- settings ----------
    def _on_watermark_toggled(self, on: bool) -> None:
        self.actions["watermark"].setText(f"Watermark: {'ON' if on else 'OFF'}")
        self.settings_panel.set_watermark_on(on)

    def _on_settings_changed(self) -> None:
        s = self.doc.settings
        if self.actions["watermark"].isChecked() != s.watermark_on:
            self.actions["watermark"].setChecked(s.watermark_on)
        self.editor.set_watermark(s.watermark_text if s.watermark_on else None)
        self.update_title()
        self.schedule_save()

    def _show_document(self, _doc=None) -> None:
        self.settings_panel.set_settings(self.doc.settings)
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
        title = self.doc.settings.title if self.doc else ""
        self.setWindowTitle(f"{APP_NAME} — {title or 'Untitled'}  ({n} step{'s' if n != 1 else ''})")

    # ---------- export (see export_flow.py) ----------
    def export(self, kind: str):
        template = self.templates.get(self.doc.settings.template, templates.STANDARD)
        path = run_export(self, self.doc, kind, template, self.qs, self.base_dir)
        if path:
            self._status(f"Exported {path}")

    def closeEvent(self, e):
        self.save_session()  # also covers a pending (debounced) autosave
        self.capture_flow.stop_hotkeys()
        self.recorder_flow.shutdown()
        super().closeEvent(e)
