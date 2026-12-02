"""The main SnapDoc window. It only *connects* the parts; each part lives in its own file:
toolbar gui/actions.py (MAIN_TOOLBAR below), icons.py, theme.py; capture gui/capture_flow.py;
panels step_list.py, step_editor.py, settings_panel.py, session_controller.py, export_flow.py; data document.py.
Flow: a panel emits a signal -> a method here changes the Document -> panels are refreshed -> autosave.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtWidgets import QComboBox, QFileDialog, QMainWindow, QMessageBox, QSpinBox, QSplitter, QToolBar

from snapdoc import APP_NAME, captioning, capture, session
from snapdoc.document import Document
from snapdoc.export import templates
from snapdoc.gui import theme
from snapdoc.gui.actions import ActionSpec, build_toolbar, retint
from snapdoc.gui.capture_flow import CaptureFlow
from snapdoc.gui.export_flow import run_export
from snapdoc.gui.session_controller import SessionController
from snapdoc.gui.settings_panel import SettingsPanel
from snapdoc.gui.step_editor import StepEditor
from snapdoc.gui.step_list import StepListPanel

MAIN_TOOLBAR = [
    ActionSpec("capture_full", "Full Screen", "Capture the whole screen (F9)", icon="capture-full"),
    ActionSpec("capture_region", "Region", "Capture part of the screen (F10)", icon="capture-region"),
    ActionSpec("capture_window", "Window", "Capture the front window (F11, Windows)", icon="capture-window"),
    ActionSpec("import", "Import", "Add existing screenshots", icon="import", separator_before=True),
    ActionSpec("move_up", "Up", "Move the selected step up", icon="up", separator_before=True),
    ActionSpec("move_down", "Down", "Move the selected step down", icon="down"),
    ActionSpec("delete", "Delete", "Remove selected step(s) (Del)", icon="delete"),
    ActionSpec("watermark", "Watermark: OFF", icon="watermark", checkable=True, separator_before=True),
    ActionSpec("export_docx", "Word", "Export a Word report", icon="word", separator_before=True),
    ActionSpec("export_pdf", "PDF", "Export a PDF report", icon="pdf"),
    ActionSpec("export_html", "HTML", "Export one web page", icon="html"),
    ActionSpec("export_md", "Markdown", "Export .md plus images folder", icon="markdown"),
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
        self.capture_flow = CaptureFlow(self, self.delay.value, self.monitor.currentData)
        self.capture_flow.captured.connect(self._on_captured)
        self.capture_flow.status.connect(self._status)
        self._build_toolbar()
        self._build_body()
        self.capture_flow.setup_hotkeys(global_hotkeys)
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
            "capture_window": lambda: self.capture_flow.start("window"),
            "import": self.import_images,
            "move_up": lambda: self.move_selected(-1),
            "move_down": lambda: self.move_selected(1),
            "delete": self.steps_panel_delete,
            "watermark": self._on_watermark_toggled,
            "export_docx": lambda: self.export("docx"),
            "export_pdf": lambda: self.export("pdf"),
            "export_html": lambda: self.export("html"),
            "export_md": lambda: self.export("md"),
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
        self.actions["theme"].setText(theme.label(theme.saved_theme(self.qs)))

    def _icon_color(self) -> str:
        return theme.tokens(theme.saved_theme(self.qs))["text"]

    def _cycle_theme(self) -> None:
        self.actions["theme"].setText(theme.cycle_theme(self.qs))
        retint(self.actions, MAIN_TOOLBAR, self._icon_color())

    def _build_body(self):
        self.steps_panel = StepListPanel()
        self.steps_panel.currentChanged.connect(self._on_current_changed)
        self.steps_panel.orderChanged.connect(self._on_order_changed)
        self.steps_panel.deleteRequested.connect(self.delete_steps)
        self.editor = StepEditor()
        self.editor.captionEdited.connect(self._on_caption_edited)
        self.editor.annotationAdded.connect(self._on_annotation_added)
        self.editor.clearAnnotations.connect(self._on_clear_annotations)
        self.editor.statusChanged.connect(self._on_status_changed)
        self.editor.noteEdited.connect(self._on_note_edited)
        self.settings_panel = SettingsPanel(self.templates)
        self.settings_panel.changed.connect(self._on_settings_changed)
        split = QSplitter(Qt.Horizontal)
        for w in (self.steps_panel, self.editor, self.settings_panel):
            split.addWidget(w)
        split.setSizes([300, 680, 320])
        self.setCentralWidget(split)
        self.statusBar()

    # ---------- steps ----------
    def _refresh_steps(self, current: str | None = None) -> None:
        self.steps_panel.set_steps(self.doc.steps, current or self.steps_panel.current_id())
        self._update_title()

    def add_image(self, img: Image.Image, caption: str = "") -> None:
        try:
            step = self.doc.add_image(img, caption)
        except OSError as e:
            QMessageBox.critical(self, APP_NAME, f"Couldn't save the screenshot:\n{e}")
            return
        self._refresh_steps(step.id)
        self.save_session()
        self.statusBar().showMessage(
            f"Captured step {len(self.doc.steps)}  ({img.width} × {img.height})", 4000
        )
        self.editor.caption.setFocus()
        self.editor.caption.selectAll()  # typing replaces a pre-filled caption

    def _on_captured(self, img: Image.Image, title: str) -> None:
        """Caption from the window title, unless QSettings "auto_caption" is false."""
        on = self.qs.value("auto_caption", True, type=bool)
        self.add_image(img, captioning.suggest_caption(title) if on else "")

    def move_selected(self, delta: int) -> None:
        sid = self.steps_panel.current_id()
        if sid and self.doc.move(sid, delta):
            self._refresh_steps(sid)
            self.save_session()

    def steps_panel_delete(self) -> None:
        self.steps_panel.request_delete()

    def delete_steps(self, ids: list[str]) -> None:
        if (
            len(ids) > 1
            and QMessageBox.question(self, APP_NAME, f"Remove {len(ids)} steps?") != QMessageBox.Yes
        ):
            return
        self.doc.remove(ids)  # image files stay on disk as a backup
        self._refresh_steps()
        self.save_session()

    def import_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Import screenshots", str(Path.home()), "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        for f in sorted(files):
            try:
                with Image.open(f) as im:
                    self.add_image(im.convert("RGB"), caption=Path(f).stem.replace("_", " "))
            except Exception as e:
                QMessageBox.warning(self, APP_NAME, f"Couldn't import {f}:\n{e}")

    def _current_step(self):
        sid = self.steps_panel.current_id()
        return self.doc.get(sid) if sid else None

    def _on_current_changed(self, sid: str | None) -> None:
        self.editor.set_step(self.doc.get(sid) if sid else None)

    def _on_order_changed(self, ids: list[str]) -> None:
        self.doc.reorder(ids)
        self.steps_panel.refresh_labels(self.doc.steps)
        self.save_session()

    def _on_caption_edited(self, text: str) -> None:
        step = self._current_step()
        if step:
            self.doc.set_caption(step.id, text)
            self.steps_panel.refresh_labels(self.doc.steps)
            self.schedule_save()

    def _on_status_changed(self, status: str) -> None:
        if step := self._current_step():
            self.doc.set_status(step.id, status)
            self.steps_panel.refresh_labels(self.doc.steps)
            self.save_session()

    def _on_note_edited(self, key: str, text: str) -> None:
        if step := self._current_step():
            self.doc.set_note(step.id, key, text)
            self.schedule_save()

    def _on_annotation_added(self, annotation) -> None:
        step = self._current_step()
        if step:
            self.doc.add_annotation(step.id, annotation)
            self.editor.refresh()
            self.steps_panel.refresh_labels(self.doc.steps)
            self.save_session()

    def _on_clear_annotations(self) -> None:
        step = self._current_step()
        if step and step.annotations:
            self.doc.clear_annotations(step.id)
            self.editor.refresh()
            self.steps_panel.refresh_labels(self.doc.steps)
            self.save_session()

    # ---------- settings ----------
    def _on_watermark_toggled(self, on: bool) -> None:
        self.actions["watermark"].setText(f"Watermark: {'ON' if on else 'OFF'}")
        self.settings_panel.set_watermark_on(on)

    def _on_settings_changed(self) -> None:
        s = self.doc.settings
        if self.actions["watermark"].isChecked() != s.watermark_on:
            self.actions["watermark"].setChecked(s.watermark_on)
        self.editor.set_watermark(s.watermark_text if s.watermark_on else None)
        self._update_title()
        self.schedule_save()

    def _show_document(self, _doc=None) -> None:
        self.settings_panel.set_settings(self.doc.settings)
        self._on_settings_changed()
        self.sessions.cancel_pending()  # showing a document is not an edit
        self._refresh_steps()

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

    def _update_title(self):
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
        super().closeEvent(e)
