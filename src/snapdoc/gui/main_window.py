"""The main SnapDoc window: toolbar, step list, preview and report settings.

Capture, export and saving live in their own modules (snapdoc.capture,
snapdoc.export, snapdoc.session); this file only wires them to the UI.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from PySide6.QtCore import QObject, QSettings, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QSpinBox,
    QSplitter,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from snapdoc import APP_NAME, capture, session
from snapdoc.export import export as export_report
from snapdoc.export.common import DEFAULT_TITLE, safe_filename
from snapdoc.gui.preview import Preview
from snapdoc.gui.region_selector import RegionCapture
from snapdoc.model import ReportSettings, Step

THUMB = QSize(160, 96)
SAVE_DELAY_MS = 400  # wait this long after typing stops before autosaving


class StepList(QListWidget):
    reordered = Signal()

    def dropEvent(self, e):
        super().dropEvent(e)
        self.reordered.emit()


class HotkeyBridge(QObject):
    """pynput calls us from another thread; a Qt signal safely hands it to the GUI thread."""

    triggered = Signal(str)


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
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
        self.steps: dict[str, Step] = {}
        self.session_dir: Path | None = None
        self.settings = ReportSettings()
        self._capturing = False
        self._loading = False
        self._restore_after = True
        self._next_id = 0
        self.region: RegionCapture | None = None
        # Autosave timer: restarted on every keystroke, fires once typing pauses.
        self._save_timer = QTimer(self, singleShot=True, interval=SAVE_DELAY_MS)
        self._save_timer.timeout.connect(self.save_session)

        self._build_toolbar()
        self._build_body()
        self._setup_hotkeys(global_hotkeys)

        last = self.qs.value("last_session", "")
        if last and session.is_session_dir(Path(last)):
            self.load_session(Path(last))
        else:
            self.new_session()

    # ---------- UI ----------
    def _build_toolbar(self):
        tb = QToolBar("Main")
        tb.setMovable(False)
        tb.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.addToolBar(tb)

        def act(text, slot, tip=""):
            a = QAction(text, self)
            a.triggered.connect(slot)
            a.setToolTip(tip or text)
            tb.addAction(a)
            return a

        act("Full Screen  (F9)", lambda: self.start_capture("full"), "Capture the whole screen")
        act("Region  (F10)", lambda: self.start_capture("region"), "Drag to capture part of the screen")
        tb.addWidget(QLabel("  Delay "))
        self.delay = QSpinBox()
        self.delay.setRange(0, 10)
        self.delay.setSuffix(" s")
        self.delay.setToolTip("Wait before capturing (e.g. to open a menu)")
        tb.addWidget(self.delay)
        tb.addWidget(QLabel("  Screen "))
        self.monitor = QComboBox()
        self.monitor.addItem("All screens", 0)
        for i in range(1, capture.monitor_count() + 1):
            self.monitor.addItem(f"Screen {i}", i)
        if self.monitor.count() > 1:
            self.monitor.setCurrentIndex(1)
        self.monitor.setToolTip("Which screen 'Full Screen' captures")
        tb.addWidget(self.monitor)
        tb.addSeparator()
        act("Import Images…", self.import_images, "Add existing screenshots (e.g. from Playwright)")
        tb.addSeparator()
        act("▲ Up", lambda: self.move_selected(-1))
        act("▼ Down", lambda: self.move_selected(1))
        act("Delete", self.delete_selected, "Remove selected step(s)  (Del)")
        tb.addSeparator()
        self.wm_action = QAction("Watermark: OFF", self)
        self.wm_action.setCheckable(True)
        self.wm_action.toggled.connect(self._on_watermark_toggled)
        tb.addAction(self.wm_action)
        tb.addSeparator()
        act("Export Word", lambda: self.export("docx"))
        act("Export PDF", lambda: self.export("pdf"))
        tb.addSeparator()
        act("New Session", self.confirm_new_session)
        act("Open Session…", self.open_session)

    def _build_body(self):
        split = QSplitter(Qt.Horizontal)

        # Left: steps
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(6, 6, 6, 6)
        lv.addWidget(QLabel("<b>Steps</b>  <span style='color:#888'>(drag to reorder)</span>"))
        self.list = StepList()
        self.list.setIconSize(THUMB)
        self.list.setSpacing(3)
        self.list.setWordWrap(True)
        self.list.setDragDropMode(QAbstractItemView.InternalMove)
        self.list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.list.currentItemChanged.connect(self._on_current_changed)
        self.list.reordered.connect(self._after_reorder)
        lv.addWidget(self.list)
        del_sc = QShortcut(QKeySequence.Delete, self.list, activated=self.delete_selected)
        del_sc.setContext(Qt.WidgetShortcut)  # only when the step list has focus
        split.addWidget(left)

        # Middle: preview + caption
        mid = QWidget()
        mv = QVBoxLayout(mid)
        mv.setContentsMargins(6, 6, 6, 6)
        self.preview = Preview()
        mv.addWidget(self.preview, 1)
        self.caption = QLineEdit()
        self.caption.setPlaceholderText("Caption for this step, e.g. “Click Add to Cart”")
        self.caption.textEdited.connect(self._on_caption_edited)
        mv.addWidget(self.caption)
        self.info = QLabel("")
        self.info.setStyleSheet("color:#777")
        mv.addWidget(self.info)
        split.addWidget(mid)

        # Right: report settings
        box = QGroupBox("Report settings")
        f = QFormLayout(box)
        self.f_title = QLineEdit()
        self.f_tester = QLineEdit()
        self.f_env = QLineEdit()
        self.f_env.setPlaceholderText("e.g. Chrome 131 / Staging")
        self.f_desc = QPlainTextEdit()
        self.f_desc.setPlaceholderText("What this test covers (optional)")
        self.f_desc.setMaximumHeight(90)
        self.f_header = QLineEdit()
        self.f_header.setPlaceholderText("Defaults to the title")
        self.f_footer = QLineEdit()
        self.f_footer.setPlaceholderText("e.g. Confidential – Internal use")
        self.f_wm_on = QCheckBox("Show watermark")
        self.f_wm_text = QLineEdit()
        self.f_ts = QCheckBox("Show capture time on each step")
        self.f_pn = QCheckBox("Page numbers in footer")
        f.addRow("Title", self.f_title)
        f.addRow("Tester", self.f_tester)
        f.addRow("Environment", self.f_env)
        f.addRow("Description", self.f_desc)
        f.addRow("Header", self.f_header)
        f.addRow("Footer", self.f_footer)
        f.addRow("", self.f_wm_on)
        f.addRow("Watermark text", self.f_wm_text)
        f.addRow("", self.f_ts)
        f.addRow("", self.f_pn)
        for w in (self.f_title, self.f_tester, self.f_env, self.f_header, self.f_footer, self.f_wm_text):
            w.textChanged.connect(self._on_settings_changed)
        self.f_desc.textChanged.connect(self._on_settings_changed)
        for w in (self.f_wm_on, self.f_ts, self.f_pn):
            w.toggled.connect(self._on_settings_changed)
        split.addWidget(box)

        split.setSizes([300, 680, 320])
        self.setCentralWidget(split)
        self.statusBar()

    # ---------- hotkeys ----------
    def _setup_hotkeys(self, global_hotkeys: bool = True):
        self.bridge = HotkeyBridge()
        self.bridge.triggered.connect(lambda mode: self.start_capture(mode, from_hotkey=True))
        self._hk = None
        try:
            if not global_hotkeys:
                raise RuntimeError("global hotkeys disabled")
            from pynput import keyboard

            self._hk = keyboard.GlobalHotKeys(
                {
                    "<f9>": lambda: self.bridge.triggered.emit("full"),
                    "<f10>": lambda: self.bridge.triggered.emit("region"),
                }
            )
            self._hk.daemon = True
            self._hk.start()
            self.statusBar().showMessage(
                "Global hotkeys active: F9 full screen, F10 region (work even when minimized)", 8000
            )
        except Exception:
            self._hk = None
            # Fall back to shortcuts that work while this window has focus
            QShortcut(QKeySequence("F9"), self, activated=lambda: self.start_capture("full"))
            QShortcut(QKeySequence("F10"), self, activated=lambda: self.start_capture("region"))

    # ---------- capture ----------
    def start_capture(self, mode: str, from_hotkey: bool = False):
        if self._capturing:
            return
        try:
            capture.check_supported()  # fail early, before hiding the window
        except capture.CaptureError as e:
            QMessageBox.warning(self, APP_NAME, str(e))
            return
        self._capturing = True
        stay_hidden = from_hotkey and self.isMinimized()
        self._restore_after = not stay_hidden
        if not stay_hidden:
            self.hide()
        QTimer.singleShot(self.delay.value() * 1000 + 350, lambda: self._do_capture(mode))

    def _do_capture(self, mode: str):
        try:
            if mode == "full":
                self.add_image(capture.grab(self.monitor.currentData()))
                self._finish_capture()
            else:
                self.region = RegionCapture(self)
                self.region.selected.connect(lambda crop: (self.add_image(crop), self._finish_capture()))
                self.region.cancelled.connect(self._finish_capture)
                self.region.start()
        except capture.CaptureError as e:
            self._finish_capture()
            QMessageBox.critical(self, APP_NAME, str(e))

    def _finish_capture(self):
        self._capturing = False
        self.region = None
        if self._restore_after:
            self.showNormal()
            self.raise_()
            self.activateWindow()
        else:
            QApplication.beep()

    # ---------- steps ----------
    def add_image(self, img: Image.Image, caption: str = "", captured_at: str | None = None):
        try:
            path = session.save_image(self.session_dir, img)
        except OSError as e:
            QMessageBox.critical(self, APP_NAME, f"Couldn't save the screenshot:\n{e}")
            return
        step = Step(str(path), caption)
        if captured_at:
            step.captured_at = captured_at
        self._add_step(step)
        item = self.list.item(self.list.count() - 1)
        self.list.setCurrentItem(item)
        self._renumber()
        self.save_session()
        self.statusBar().showMessage(f"Captured step {self.list.count()}  ({img.width} × {img.height})", 4000)
        self.caption.setFocus()

    def _add_step(self, step: Step) -> str:
        """Register a step and append it to the list; returns its id."""
        self._next_id += 1
        sid = f"s{self._next_id}"  # unique key for this step in the list
        self.steps[sid] = step
        self.list.addItem(self._make_item(sid))
        return sid

    def _make_item(self, sid: str) -> QListWidgetItem:
        step = self.steps[sid]
        pm = QPixmap(step.image_path)
        icon = QIcon(pm.scaled(THUMB, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        item = QListWidgetItem(icon, "")
        item.setData(Qt.UserRole, sid)
        item.setSizeHint(QSize(THUMB.width() + 140, THUMB.height() + 10))
        return item

    def ordered_steps(self) -> list[Step]:
        return [self.steps[self.list.item(i).data(Qt.UserRole)] for i in range(self.list.count())]

    def _renumber(self):
        for i in range(self.list.count()):
            it = self.list.item(i)
            cap = self.steps[it.data(Qt.UserRole)].caption
            it.setText(f"{i + 1}. {cap or '(no caption)'}")

    def _after_reorder(self):
        self._renumber()
        self.save_session()

    def move_selected(self, delta: int):
        row = self.list.currentRow()
        new = row + delta
        if row < 0 or not (0 <= new < self.list.count()):
            return
        item = self.list.takeItem(row)
        self.list.insertItem(new, item)
        self.list.setCurrentRow(new)
        self._after_reorder()

    def delete_selected(self):
        items = self.list.selectedItems()
        if not items:
            return
        if (
            len(items) > 1
            and QMessageBox.question(self, APP_NAME, f"Remove {len(items)} steps?") != QMessageBox.Yes
        ):
            return
        for it in items:
            sid = it.data(Qt.UserRole)
            self.list.takeItem(self.list.row(it))
            self.steps.pop(sid, None)  # image file is kept on disk as a backup
        self._renumber()
        self.save_session()
        if self.list.count() == 0:
            self._on_current_changed(None, None)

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

    def _on_current_changed(self, cur, _prev):
        if cur is None:
            self.preview.set_pixmap(None)
            self.caption.clear()
            self.caption.setEnabled(False)
            self.info.setText("")
            return
        step = self.steps[cur.data(Qt.UserRole)]
        pm = QPixmap(step.image_path)
        self.preview.set_pixmap(pm)
        self.caption.setEnabled(True)
        self.caption.setText(step.caption)
        self.info.setText(f"{pm.width()} × {pm.height()} px   ·   captured {step.captured_at}")

    def _on_caption_edited(self, text):
        it = self.list.currentItem()
        if not it:
            return
        self.steps[it.data(Qt.UserRole)].caption = text
        self._renumber()
        self.schedule_save()

    # ---------- settings ----------
    def _on_watermark_toggled(self, on):
        self.wm_action.setText(f"Watermark: {'ON' if on else 'OFF'}")
        if self.f_wm_on.isChecked() != on:
            self.f_wm_on.setChecked(on)

    def _on_settings_changed(self, *_):
        if self._loading:
            return
        s = self.settings
        s.title = self.f_title.text()
        s.tester = self.f_tester.text()
        s.environment = self.f_env.text()
        s.description = self.f_desc.toPlainText()
        s.header_text = self.f_header.text()
        s.footer_text = self.f_footer.text()
        s.watermark_on = self.f_wm_on.isChecked()
        s.watermark_text = self.f_wm_text.text()
        s.show_timestamps = self.f_ts.isChecked()
        s.page_numbers = self.f_pn.isChecked()
        if self.wm_action.isChecked() != s.watermark_on:
            self.wm_action.setChecked(s.watermark_on)
        self.preview.set_watermark(s.watermark_text if s.watermark_on else None)
        self.schedule_save()

    def _settings_to_form(self):
        self._loading = True
        s = self.settings
        self.f_title.setText(s.title)
        self.f_tester.setText(s.tester)
        self.f_env.setText(s.environment)
        self.f_desc.setPlainText(s.description)
        self.f_header.setText(s.header_text)
        self.f_footer.setText(s.footer_text)
        self.f_wm_on.setChecked(s.watermark_on)
        self.f_wm_text.setText(s.watermark_text)
        self.f_ts.setChecked(s.show_timestamps)
        self.f_pn.setChecked(s.page_numbers)
        self.wm_action.setChecked(s.watermark_on)
        self.preview.set_watermark(s.watermark_text if s.watermark_on else None)
        self._loading = False

    # ---------- sessions (auto-saved) ----------
    def new_session(self):
        self.flush_save()
        self.session_dir = session.new_session_dir(self.base_dir)
        self.steps.clear()
        self.list.clear()
        keep = self.settings
        self.settings = ReportSettings(
            tester=keep.tester,
            environment=keep.environment,
            footer_text=keep.footer_text,
            header_text=keep.header_text,
        )
        self._settings_to_form()
        self._on_current_changed(None, None)
        self.save_session()
        self._update_title()

    def confirm_new_session(self):
        if (
            self.steps
            and QMessageBox.question(
                self,
                APP_NAME,
                "Start a new session?\nThe current one is saved and can be reopened with Open Session.",
            )
            != QMessageBox.Yes
        ):
            return
        self.new_session()

    def open_session(self):
        d = QFileDialog.getExistingDirectory(self, "Open a session folder", str(self.base_dir / "sessions"))
        if d:
            if not session.is_session_dir(Path(d)):
                QMessageBox.warning(self, APP_NAME, "That folder isn't a SnapDoc session.")
                return
            self.load_session(Path(d))

    def load_session(self, d: Path):
        self.flush_save()
        try:
            loaded = session.load(d)
        except session.SessionError as e:
            QMessageBox.warning(self, APP_NAME, f"Couldn't open session:\n{e}")
            return self.new_session()
        self.session_dir = loaded.folder
        self.steps.clear()
        self.list.clear()
        self.settings = loaded.settings
        for step in loaded.steps:
            self._add_step(step)
        self._renumber()
        self._settings_to_form()
        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self._on_current_changed(None, None)
        if loaded.missing_files:
            self.statusBar().showMessage(
                f"{len(loaded.missing_files)} screenshot file(s) were missing and were skipped.", 10000
            )
        self.qs.setValue("last_session", str(d))
        self._update_title()

    def schedule_save(self):
        """Save soon (used while typing, so we don't write the file on every key)."""
        if not self._loading:
            self._save_timer.start()

    def flush_save(self):
        """Write any pending autosave right now."""
        if self._save_timer.isActive():
            self._save_timer.stop()
            self.save_session()

    def save_session(self):
        self._save_timer.stop()
        if self._loading or not self.session_dir:
            return
        try:
            session.save(session.Session(self.session_dir, self.settings, self.ordered_steps()))
        except OSError as e:
            # Don't interrupt the user with a dialog on every autosave; the status bar is enough.
            self.statusBar().showMessage(f"Autosave failed: {e}", 10000)
            return
        self.qs.setValue("last_session", str(self.session_dir))
        self._update_title()

    def _update_title(self):
        n = self.list.count()
        self.setWindowTitle(
            f"{APP_NAME} — {self.settings.title or 'Untitled'}  ({n} step{'s' if n != 1 else ''})"
        )

    # ---------- export ----------
    def export(self, kind: str):
        steps = self.ordered_steps()
        if not steps:
            QMessageBox.information(self, APP_NAME, "Capture at least one screenshot first.")
            return
        ext, label = (".docx", "Word document (*.docx)") if kind == "docx" else (".pdf", "PDF (*.pdf)")
        out_dir = Path(self.qs.value("last_export_dir", str(self.base_dir)))
        out_dir.mkdir(parents=True, exist_ok=True)
        default = out_dir / (safe_filename(self.settings.title or DEFAULT_TITLE) + ext)
        path, _ = QFileDialog.getSaveFileName(self, f"Export {kind.upper()}", str(default), label)
        if not path:
            return
        if not path.lower().endswith(ext):
            path += ext
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            export_report(kind, steps, self.settings, path)
        except PermissionError:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(
                self,
                APP_NAME,
                "Couldn't save — is that file open in another program? Close it and try again.",
            )
            return
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, APP_NAME, f"Export failed:\n{e}")
            return
        QApplication.restoreOverrideCursor()
        self.qs.setValue("last_export_dir", str(Path(path).parent))
        self.statusBar().showMessage(f"Exported {path}", 8000)
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def closeEvent(self, e):
        self.save_session()  # also covers a pending (debounced) autosave
        if self._hk:
            try:
                self._hk.stop()
            except Exception:
                pass
        super().closeEvent(e)
