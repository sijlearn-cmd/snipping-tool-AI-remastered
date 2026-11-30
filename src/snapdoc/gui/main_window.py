"""SnapDoc - capture screenshots of a test flow and export them as a Word or PDF report.

Run:  python app.py   (or use the run_windows.bat / run_mac.command launchers)
"""
from __future__ import annotations

import datetime as dt
import io
import json
import re
import sys
import uuid
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QObject, QPoint, QRect, QSettings, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import (QAction, QColor, QDesktopServices, QGuiApplication, QIcon,
                           QKeySequence, QPainter, QPen, QPixmap, QShortcut)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
                               QFileDialog, QFormLayout, QGroupBox, QLabel, QLineEdit,
                               QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
                               QPlainTextEdit, QSpinBox, QSplitter, QToolBar, QVBoxLayout,
                               QWidget)

import capture
from report import ReportSettings, Step, export_docx, export_pdf

APP_NAME = "SnapDoc"
BASE_DIR = Path.home() / "Documents" / APP_NAME
THUMB = QSize(160, 96)


def pil_to_pixmap(img: Image.Image) -> QPixmap:
    buf = io.BytesIO()
    img.save(buf, "BMP")
    pm = QPixmap()
    pm.loadFromData(buf.getvalue(), "BMP")
    return pm


def safe_filename(name: str) -> str:
    return re.sub(r'[<>:"/\\|?*]+', "_", name).strip() or "report"


# --------------------------------------------------------------------------
# Region selection overlay
# --------------------------------------------------------------------------
class RegionSelector(QWidget):
    """Shows a frozen screenshot of the desktop; the user drags a rectangle."""
    selected = Signal(object)   # PIL.Image
    cancelled = Signal()

    def __init__(self, img: Image.Image):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.img = img
        self.pm = pil_to_pixmap(img)
        self.setGeometry(QGuiApplication.primaryScreen().virtualGeometry())
        self.setCursor(Qt.CrossCursor)
        self.origin: QPoint | None = None
        self.sel = QRect()
        self._done = False

    def _to_image_rect(self, r: QRect) -> QRect:
        sx = self.img.width / max(1, self.width())
        sy = self.img.height / max(1, self.height())
        return QRect(round(r.x() * sx), round(r.y() * sy), round(r.width() * sx), round(r.height() * sy))

    def paintEvent(self, _):
        p = QPainter(self)
        p.drawPixmap(self.rect(), self.pm)
        p.fillRect(self.rect(), QColor(0, 0, 0, 110))
        if self.sel.isValid() and not self.sel.isEmpty():
            r = self.sel.normalized()
            src = self._to_image_rect(r)
            p.drawPixmap(r, self.pm, src)
            p.setPen(QPen(QColor("#2f80ed"), 2))
            p.drawRect(r)
            label = f"{src.width()} × {src.height()}"
            p.fillRect(QRect(r.left(), max(0, r.top() - 24), 110, 22), QColor(0, 0, 0, 170))
            p.setPen(Qt.white)
            p.drawText(QRect(r.left(), max(0, r.top() - 24), 110, 22), Qt.AlignCenter, label)
        else:
            f = p.font()
            f.setPointSize(16)
            p.setFont(f)
            p.setPen(Qt.white)
            p.drawText(self.rect(), Qt.AlignCenter, "Drag to select an area   ·   Esc to cancel")

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            return self._cancel()
        self.origin = e.position().toPoint()
        self.sel = QRect(self.origin, self.origin)
        self.update()

    def mouseMoveEvent(self, e):
        if self.origin is not None:
            self.sel = QRect(self.origin, e.position().toPoint()).normalized()
            self.update()

    def mouseReleaseEvent(self, e):
        if self.origin is None:
            return
        r = self.sel.normalized()
        self.origin = None
        if r.width() < 5 or r.height() < 5:
            self.sel = QRect()
            self.update()
            return
        src = self._to_image_rect(r)
        crop = self.img.crop((src.left(), src.top(), src.left() + src.width(), src.top() + src.height()))
        self._done = True
        self.close()
        self.selected.emit(crop)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self._cancel()

    def _cancel(self):
        self._done = True
        self.close()
        self.cancelled.emit()

    def closeEvent(self, e):
        if not self._done:
            self._done = True
            self.cancelled.emit()
        super().closeEvent(e)


# --------------------------------------------------------------------------
# Preview (shows the watermark live so the toggle is visible)
# --------------------------------------------------------------------------
class Preview(QWidget):
    def __init__(self):
        super().__init__()
        self.pm: QPixmap | None = None
        self.wm: str | None = None
        self.setMinimumSize(320, 240)

    def set_pixmap(self, pm):
        self.pm = pm
        self.update()

    def set_watermark(self, text):
        self.wm = text or None
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), QColor("#eef0f3"))
        if not self.pm or self.pm.isNull():
            p.setPen(QColor("#777"))
            p.drawText(self.rect(), Qt.AlignCenter,
                       "Capture a screen to get started\n\nF9 = full screen     F10 = select a region")
            return
        size = self.pm.size().scaled(self.size() - QSize(24, 24), Qt.KeepAspectRatio)
        r = QRect(QPoint(0, 0), size)
        r.moveCenter(self.rect().center())
        p.drawPixmap(r, self.pm)
        p.setPen(QColor("#c8ccd2"))
        p.drawRect(r.adjusted(0, 0, -1, -1))
        if self.wm:
            p.save()
            p.translate(r.center())
            p.rotate(-45)
            f = p.font()
            f.setBold(True)
            f.setPixelSize(max(18, int(min(r.width(), r.height()) / 4)))
            p.setFont(f)
            p.setPen(QColor(140, 140, 140, 120))
            p.drawText(QRect(-r.width(), -r.height() // 2, r.width() * 2, r.height()), Qt.AlignCenter, self.wm)
            p.restore()


class StepList(QListWidget):
    reordered = Signal()

    def dropEvent(self, e):
        super().dropEvent(e)
        self.reordered.emit()


class HotkeyBridge(QObject):
    triggered = Signal(str)


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1280, 800)
        self.qs = QSettings(APP_NAME, APP_NAME)
        self.steps: dict[str, Step] = {}
        self.session_dir: Path | None = None
        self.settings = ReportSettings()
        self._capturing = False
        self._loading = False
        self.selector = None

        self._build_toolbar()
        self._build_body()
        self._setup_hotkeys()

        last = self.qs.value("last_session", "")
        if last and (Path(last) / "session.json").exists():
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
    def _setup_hotkeys(self):
        self.bridge = HotkeyBridge()
        self.bridge.triggered.connect(lambda mode: self.start_capture(mode, from_hotkey=True))
        self._hk = None
        try:
            from pynput import keyboard
            self._hk = keyboard.GlobalHotKeys({
                "<f9>": lambda: self.bridge.triggered.emit("full"),
                "<f10>": lambda: self.bridge.triggered.emit("region"),
            })
            self._hk.daemon = True
            self._hk.start()
            self.statusBar().showMessage("Global hotkeys active: F9 full screen, F10 region (work even when minimized)", 8000)
        except Exception:
            self._hk = None
            # Fall back to shortcuts that work while this window has focus
            QShortcut(QKeySequence("F9"), self, activated=lambda: self.start_capture("full"))
            QShortcut(QKeySequence("F10"), self, activated=lambda: self.start_capture("region"))

    # ---------- capture ----------
    def start_capture(self, mode: str, from_hotkey: bool = False):
        if self._capturing:
            return
        self._capturing = True
        stay_hidden = from_hotkey and self.isMinimized()
        self._restore_after = not stay_hidden
        if not stay_hidden:
            self.hide()
        QTimer.singleShot(self.delay.value() * 1000 + 350, lambda: self._do_capture(mode))

    def _do_capture(self, mode: str):
        try:
            img = capture.grab(0 if mode == "region" else self.monitor.currentData())
        except Exception as e:
            self._finish_capture()
            QMessageBox.critical(self, APP_NAME, f"Screen capture failed:\n{e}\n\n"
                                 "On macOS, allow screen recording for your terminal/Python in "
                                 "System Settings → Privacy & Security → Screen Recording.")
            return
        if mode == "full":
            self.add_image(img)
            self._finish_capture()
        else:
            self.selector = RegionSelector(img)
            self.selector.selected.connect(lambda crop: (self.add_image(crop), self._finish_capture()))
            self.selector.cancelled.connect(self._finish_capture)
            self.selector.show()
            self.selector.raise_()
            self.selector.activateWindow()

    def _finish_capture(self):
        self._capturing = False
        self.selector = None
        if self._restore_after:
            self.showNormal()
            self.raise_()
            self.activateWindow()
        else:
            QApplication.beep()

    # ---------- steps ----------
    def add_image(self, img: Image.Image, caption: str = "", captured_at: str | None = None):
        sid = uuid.uuid4().hex[:10]
        path = self.session_dir / f"step_{dt.datetime.now():%Y%m%d_%H%M%S}_{sid}.png"
        img.save(path, "PNG", optimize=False)  # PNG = lossless, keeps text crisp
        step = Step(str(path), caption)
        if captured_at:
            step.captured_at = captured_at
        self.steps[sid] = step
        item = self._make_item(sid)
        self.list.addItem(item)
        self.list.setCurrentItem(item)
        self._renumber()
        self.save_session()
        self.statusBar().showMessage(f"Captured step {self.list.count()}  ({img.width} × {img.height})", 4000)
        self.caption.setFocus()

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
        if len(items) > 1 and QMessageBox.question(self, APP_NAME, f"Remove {len(items)} steps?") != QMessageBox.Yes:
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
        files, _ = QFileDialog.getOpenFileNames(self, "Import screenshots", str(Path.home()),
                                                "Images (*.png *.jpg *.jpeg *.bmp)")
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
        self.save_session()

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
        self.save_session()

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
        self.session_dir = BASE_DIR / "sessions" / dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.steps.clear()
        self.list.clear()
        keep = self.settings
        self.settings = ReportSettings(tester=keep.tester, environment=keep.environment,
                                       footer_text=keep.footer_text, header_text=keep.header_text)
        self._settings_to_form()
        self._on_current_changed(None, None)
        self.save_session()
        self._update_title()

    def confirm_new_session(self):
        if self.steps and QMessageBox.question(
                self, APP_NAME, "Start a new session?\nThe current one is saved and can be reopened "
                                "with Open Session.") != QMessageBox.Yes:
            return
        self.new_session()

    def open_session(self):
        d = QFileDialog.getExistingDirectory(self, "Open a session folder", str(BASE_DIR / "sessions"))
        if d:
            if not (Path(d) / "session.json").exists():
                QMessageBox.warning(self, APP_NAME, "That folder isn't a SnapDoc session.")
                return
            self.load_session(Path(d))

    def load_session(self, d: Path):
        try:
            data = json.loads((d / "session.json").read_text(encoding="utf-8"))
        except Exception as e:
            QMessageBox.warning(self, APP_NAME, f"Couldn't open session:\n{e}")
            return self.new_session()
        self.session_dir = d
        self.steps.clear()
        self.list.clear()
        self.settings = ReportSettings.from_dict(data.get("settings"))
        for s in data.get("steps", []):
            p = d / s["file"]
            if not p.exists():
                continue
            sid = uuid.uuid4().hex[:10]
            self.steps[sid] = Step(str(p), s.get("caption", ""), s.get("captured_at", ""))
            self.list.addItem(self._make_item(sid))
        self._renumber()
        self._settings_to_form()
        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self._on_current_changed(None, None)
        self.qs.setValue("last_session", str(d))
        self._update_title()

    def save_session(self):
        if self._loading or not self.session_dir:
            return
        data = {
            "app": APP_NAME, "version": 1,
            "settings": self.settings.to_dict(),
            "steps": [{"file": Path(s.image_path).name, "caption": s.caption, "captured_at": s.captured_at}
                      for s in self.ordered_steps()],
        }
        tmp = self.session_dir / "session.json.tmp"
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        tmp.replace(self.session_dir / "session.json")
        self.qs.setValue("last_session", str(self.session_dir))
        self._update_title()

    def _update_title(self):
        n = self.list.count()
        self.setWindowTitle(f"{APP_NAME} — {self.settings.title or 'Untitled'}  ({n} step{'s' if n != 1 else ''})")

    # ---------- export ----------
    def export(self, kind: str):
        steps = self.ordered_steps()
        if not steps:
            QMessageBox.information(self, APP_NAME, "Capture at least one screenshot first.")
            return
        ext, label = (".docx", "Word document (*.docx)") if kind == "docx" else (".pdf", "PDF (*.pdf)")
        out_dir = Path(self.qs.value("last_export_dir", str(BASE_DIR)))
        out_dir.mkdir(parents=True, exist_ok=True)
        default = out_dir / (safe_filename(self.settings.title or "Test Evidence Report") + ext)
        path, _ = QFileDialog.getSaveFileName(self, f"Export {kind.upper()}", str(default), label)
        if not path:
            return
        if not path.lower().endswith(ext):
            path += ext
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            (export_docx if kind == "docx" else export_pdf)(steps, self.settings, path)
        except PermissionError:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, APP_NAME, "Couldn't save — is that file open in another program? "
                                                "Close it and try again.")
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
        self.save_session()
        if self._hk:
            try:
                self._hk.stop()
            except Exception:
                pass
        super().closeEvent(e)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
