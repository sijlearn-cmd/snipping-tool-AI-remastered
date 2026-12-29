"""Step editing: add / import / move / delete steps, and caption, status, notes and marks.

One job only: turn panel signals into `Document` edits, then refresh the panels and autosave.
`main_window.py` builds the panels and connects their signals here (see `connect`).
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PIL import Image
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFileDialog, QInputDialog, QMessageBox

from snapdoc import APP_NAME, captioning, ocr
from snapdoc.gui.ocr_setup import ensure_ocr, offer_repair
from snapdoc.gui.qt_utils import pil_to_pixmap
from snapdoc.imaging.operations import Crop, Resize
from snapdoc.imaging.render import render_step

if TYPE_CHECKING:
    from snapdoc.gui.main_window import MainWindow
    from snapdoc.model import Step
    from snapdoc.ui_element import ElementInfo


class _ReadSignals(QObject):
    done = Signal(object, str, bool)  # lines (a list), or [] with a plain error; True = needs repair


class _ReadWorker(QRunnable):
    """Reads the text off an image away from the UI thread (recognition can take seconds)."""

    def __init__(self, img: Image.Image, signals: _ReadSignals) -> None:
        super().__init__()
        self.img = img
        self.signals = signals

    def run(self) -> None:
        try:
            lines = [b.text for b in ocr.recognize(self.img)]
            self.signals.done.emit(lines, "", False)
        except ocr.OcrUnavailable as err:
            self.signals.done.emit([], str(err) or "Text recognition is not available", True)
        except Exception as err:  # noqa: BLE001 - any failure becomes a plain status message
            self.signals.done.emit([], str(err) or "Reading text failed", False)


class StepFlow:
    def __init__(self, window: MainWindow):
        self.w = window

    def connect(self) -> None:
        """Wire the step list and editor signals to the handlers below."""
        w = self.w
        w.steps_panel.currentChanged.connect(self.on_current_changed)
        w.steps_panel.orderChanged.connect(self.on_order_changed)
        w.steps_panel.deleteRequested.connect(self.delete_steps)
        w.steps_panel.undoDeleteRequested.connect(self.undo_delete)
        w.steps_panel.copyImageRequested.connect(self.copy_image)
        w.steps_panel.copyCaptionRequested.connect(self.copy_caption)
        w.steps_panel.copyTextRequested.connect(self.copy_text)
        w.editor.captionEdited.connect(self.on_caption_edited)
        w.editor.annotationAdded.connect(self.on_annotation_added)
        w.editor.annotationsAdded.connect(self.on_annotations_added)
        w.editor.annotationMoved.connect(self.on_annotation_moved)
        w.editor.annotationDeleted.connect(self.on_annotation_deleted)
        w.editor.annotationRestyled.connect(self.on_annotation_restyled)
        w.editor.clearAnnotations.connect(self.on_clear_annotations)
        w.editor.undoRequested.connect(lambda: self._undo_redo(redo=False))
        w.editor.redoRequested.connect(lambda: self._undo_redo(redo=True))
        w.editor.resetCrop.connect(self.on_reset_crop)
        w.editor.statusChanged.connect(self.on_status_changed)
        w.steps_panel.statusRequested.connect(self.on_row_status)
        w.editor.noteEdited.connect(self.on_note_edited)

    # ---------- helpers ----------
    def refresh(self, current: str | None = None) -> None:
        """Redraw the step list (keeping or moving the selection) and the window title."""
        w = self.w
        w.steps_panel.set_steps(w.doc.steps, current or w.steps_panel.current_id())
        w.steps_panel.set_undo_available(w.doc.can_restore)  # a newly opened session has none
        w.update_title()
        self.show_position(w.steps_panel.current_id())

    def _changed(self, save_now: bool = True) -> None:
        """After an edit: update the list labels, then save now or after a short pause."""
        self.w.steps_panel.refresh_labels(self.w.doc.steps)
        self.w.save_session() if save_now else self.w.schedule_save()

    def current_step(self) -> Step | None:
        sid = self.w.steps_panel.current_id()
        return self.w.doc.get(sid) if sid else None

    def _warn_missing(self, steps: list[Step]) -> None:
        names = "\n".join(Path(s.image_path).name for s in steps)
        QMessageBox.warning(
            self.w, APP_NAME, f"The screenshot file is missing:\n{names}\n\nUse Replace to repair the step."
        )

    def _step_with_image(self) -> Step | None:
        """The current step, if its screenshot file is still there; says so when it isn't."""
        step = self.current_step()
        if step and not Path(step.image_path).is_file():
            self._warn_missing([step])
            return None
        return step

    # ---------- adding steps ----------
    def add_image(self, img: Image.Image, caption: str = "", source: dict[str, str] | None = None) -> None:
        w = self.w
        try:
            step = w.doc.add_image(img, caption, source)
        except OSError as e:
            QMessageBox.critical(w, APP_NAME, f"Couldn't save the screenshot:\n{e}")
            return
        self.refresh(step.id)
        w.save_session()
        w.statusBar().showMessage(f"Captured step {len(w.doc.steps)}  ({img.width} × {img.height})", 4000)
        w.editor.caption.setFocus()
        w.editor.caption.selectAll()  # typing replaces a pre-filled caption

    def on_captured(self, img: Image.Image, element: ElementInfo | None) -> None:
        """Caption from the focused control, unless QSettings "auto_caption" is false.

        No control, or one without a name, gives an empty caption (never the window title).
        """
        on = self.w.qs.value("auto_caption", True, type=bool)
        caption = captioning.focus_caption(element) if on else ""
        source = {"kind": element.kind, "name": element.name} if caption and element else None
        self.add_image(img, caption, source)

    def import_images(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self.w, "Import screenshots", str(Path.home()), "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        for f in sorted(files):
            try:
                with Image.open(f) as im:
                    self.add_image(im.convert("RGB"), caption=Path(f).stem.replace("_", " "))
            except Exception as e:
                QMessageBox.warning(self.w, APP_NAME, f"Couldn't import {f}:\n{e}")

    def duplicate_selected(self) -> None:
        """Copy the selected step (caption, notes, marks) right below it."""
        if step := self._step_with_image():
            try:
                twin = self.w.doc.duplicate(step.id)
            except OSError as e:
                QMessageBox.critical(self.w, APP_NAME, f"Couldn't duplicate the step:\n{e}")
                return
            self.refresh(twin.id)
            self.w.save_session()

    def replace_selected_image(self) -> None:
        """Pick an image file to replace the selected step's screenshot; caption and notes stay."""
        step = self.current_step()
        if not step:
            return
        f, _ = QFileDialog.getOpenFileName(
            self.w, "Replace screenshot", str(Path.home()), "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not f:
            return
        was_missing = not Path(step.image_path).is_file()
        try:
            with Image.open(f) as im:
                self.w.doc.replace_image(step.id, im.convert("RGB"))
        except Exception as e:
            QMessageBox.warning(self.w, APP_NAME, f"Couldn't replace the screenshot with {f}:\n{e}")
            return
        self.refresh(step.id)
        self.w.editor.set_step(step)
        self.w.save_session()
        if was_missing and step.annotations:  # old size unknown: the marks may not line up
            QMessageBox.warning(
                self.w,
                APP_NAME,
                "Check the marks and redaction boxes on this step. The old screenshot was missing, "
                "so they may not line up with the new picture.",
            )

    # ---------- auto-fit ----------
    def auto_fit(self) -> None:
        """Ask for a width, then shrink every wider step (non-destructive Resize operation)."""
        width, ok = QInputDialog.getInt(
            self.w, "Auto-fit", "Shrink screenshots wider than (pixels):", 1280, 100, 20000
        )
        if ok:
            self.auto_fit_width(width)

    def auto_fit_width(self, width: int) -> None:
        """Give each step wider than `width` a Resize (reusing its own); narrower steps are untouched.

        Width is measured after any Crop, because that is what the report shows."""
        missing = []
        for step in self.w.doc.steps:
            if not Path(step.image_path).is_file():
                missing.append(step)
                continue
            with Image.open(step.image_path) as im:
                shown = im.width
            crop = next((op for op in step.operations if isinstance(op, Crop)), None)
            if crop:
                shown = min(shown, crop.w)
            if shown <= width:
                continue
            ops = list(step.operations)
            resize = next((op for op in ops if isinstance(op, Resize)), None)
            if resize:
                resize.max_width = width
            else:
                ops.append(Resize(max_width=width))
            self.w.doc.set_operations(step.id, ops)
        self.w.editor.refresh()
        self._changed()
        if missing:
            self._warn_missing(missing)

    # ---------- order and removal ----------
    def move_selected(self, delta: int) -> None:
        sid = self.w.steps_panel.current_id()
        if sid and self.w.doc.move(sid, delta):
            self.refresh(sid)
            self.w.save_session()

    def delete_steps(self, ids: list[str]) -> None:
        w = self.w
        if len(ids) > 1 and QMessageBox.question(w, APP_NAME, f"Remove {len(ids)} steps?") != QMessageBox.Yes:
            return
        target = self._selection_after_delete(ids)
        w.doc.remove(ids)  # image files stay on disk as a backup
        self.refresh(target)
        w.save_session()

    def _selection_after_delete(self, ids: list[str]) -> str | None:
        """The current step if it stays, else the next one that does, else the previous one."""
        current = self.w.steps_panel.current_id()
        if not current:
            return None
        order = self.w.doc.ids()
        i = order.index(current)
        return next((s for s in order[i:] + order[:i][::-1] if s not in ids), None)

    def undo_delete(self) -> None:
        """Put the last deleted step(s) back and select the first of them."""
        if restored := self.w.doc.restore_removed():
            self.refresh(restored[0])
            self.w.save_session()

    def copy_image(self) -> None:
        """Put the current step's image, with marks and operations, on the clipboard."""
        if step := self._step_with_image():
            QGuiApplication.clipboard().setImage(pil_to_pixmap(render_step(step)).toImage())

    def copy_caption(self) -> None:
        step = self.current_step()
        if step:
            QGuiApplication.clipboard().setText(step.caption)

    def copy_text(self) -> None:
        """Read the text off the current step (marks and crop applied, so redacted text stays hidden)."""
        step = self._step_with_image()
        if step is None:
            return
        w = self.w
        if not ocr.available() and not ensure_ocr(w):
            w.statusBar().showMessage("Text recognition is not available", 8000)
            return
        w.statusBar().showMessage("Reading text…")
        signals = _ReadSignals()
        self._read_signals = signals  # keep alive until the worker reports back
        signals.done.connect(self._on_text_read)
        QThreadPool.globalInstance().start(_ReadWorker(render_step(step), signals))

    def _on_text_read(self, lines: list, error: str, needs_repair: bool = False) -> None:
        bar = self.w.statusBar()
        if needs_repair:
            offer_repair(self.w)  # found but would not load: the shared setup dialog, once
            bar.showMessage(error, 8000)
        elif error:
            bar.showMessage(error, 8000)
        elif not lines:
            bar.showMessage("No text found on this step", 8000)
        else:
            QGuiApplication.clipboard().setText("\n".join(lines))
            bar.showMessage(
                f"Copied {len(lines)} lines of text" if len(lines) != 1 else "Copied 1 line of text", 8000
            )

    def on_order_changed(self, ids: list[str]) -> None:
        self.w.doc.reorder(ids)
        self._changed()

    # ---------- editing the selected step ----------
    def on_current_changed(self, sid: str | None) -> None:
        self.w.editor.set_step(self.w.doc.get(sid) if sid else None)
        self.show_position(sid)

    def show_position(self, sid: str | None) -> None:
        """Keep the editor's "Step N of M" heading in step with the list."""
        doc = self.w.doc
        self.w.editor.set_position(doc.index(sid) if sid else None, len(doc.steps))

    def on_caption_edited(self, text: str) -> None:
        if step := self.current_step():
            self.w.doc.set_caption(step.id, text)
            self._changed(save_now=False)

    def on_status_changed(self, status: str) -> None:
        if step := self.current_step():
            self.w.doc.set_status(step.id, status)
            self._changed()

    def on_row_status(self, sid: str, status: str) -> None:
        """A Pass / Fail / Blocked button (or P / F / B / 0) on a list row. If saving fails, undo it."""
        w = self.w
        old = w.doc.get(sid).extra.get("status", "")
        w.doc.set_status(sid, status)
        try:
            w.doc.save()
        except OSError as e:
            w.doc.set_status(sid, old)
            w.statusBar().showMessage(f"Autosave failed: {e}", 8000)
            return
        self._changed()
        if sid == w.steps_panel.current_id():
            w.editor.header.set_status(status)

    def on_note_edited(self, key: str, text: str) -> None:
        if step := self.current_step():
            self.w.doc.set_note(step.id, key, text)
            self.w.schedule_save()

    def on_annotation_added(self, annotation) -> None:
        """The preview emits marks, and (from the Crop tool) a Crop operation."""
        if isinstance(annotation, Crop):
            self._set_crop(annotation)
        elif step := self.current_step():
            self.w.doc.add_annotation(step.id, annotation)
            self.w.editor.refresh()
            self._changed()

    def on_annotations_added(self, marks: list) -> None:
        """Several marks (accepted redactions) go in as one undo step."""
        if step := self.current_step():
            self.w.doc.add_annotations(step.id, marks)
            self.w.editor.refresh()
            self._changed()

    def on_annotation_moved(self, index: int, dx: int, dy: int) -> None:
        if (step := self.current_step()) and 0 <= index < len(step.annotations):
            self.w.doc.move_annotation(step.id, index, dx, dy)
            self.w.editor.refresh()
            self._changed()

    def on_annotation_deleted(self, index: int) -> None:
        """Remove one mark; the step and its other marks stay."""
        if (step := self.current_step()) and 0 <= index < len(step.annotations):
            self.w.doc.remove_annotation(step.id, index)
            self.w.editor.refresh()
            self._changed()

    def on_annotation_restyled(self, index: int, color, width) -> None:
        """Colour bar pick with a mark selected: restyle just that mark."""
        if (step := self.current_step()) and 0 <= index < len(step.annotations):
            if self.w.doc.restyle_annotation(step.id, index, color, width):
                self.w.editor.refresh()
                self._changed()

    def _set_crop(self, crop: Crop | None) -> None:
        """Replace any earlier Crop (keeping other operations such as Resize); None removes it."""
        if step := self.current_step():
            others = [op for op in step.operations if not isinstance(op, Crop)]
            self.w.doc.set_operations(step.id, [crop, *others] if crop else others)
            self.w.editor.refresh()
            self._changed()

    def on_reset_crop(self) -> None:
        self._set_crop(None)

    def on_clear_annotations(self) -> None:
        step = self.current_step()
        if step and step.annotations:
            self.w.doc.clear_annotations(step.id)
            self.w.editor.refresh()
            self._changed()

    def _undo_redo(self, redo: bool) -> None:
        """Ctrl+Z / Ctrl+Y on the current step's marks."""
        if step := self.current_step():
            if (self.w.doc.redo if redo else self.w.doc.undo)(step.id):
                self.w.editor.refresh()
                self._changed()
