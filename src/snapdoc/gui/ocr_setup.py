"""Offer the one-time text-recognition download (ADR 0004) the first time it is needed.

`ensure_ocr(parent)` returns True when text recognition can run. The download runs on a worker
thread; the worker only reports through signals and never touches a widget.
"""

from __future__ import annotations

from urllib.parse import urlparse

from PIL import Image
from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from snapdoc import ocr, ocr_models


def source_hosts() -> str:
    return ", ".join(sorted({urlparse(f.url).hostname or "?" for f in ocr_models.MODEL_FILES}))


def size_mb() -> int:
    return max(1, round(ocr_models.total_bytes() / 1_000_000))


def explanation() -> str:
    return (
        "Finding sensitive data reads the text in your screenshots. That needs a one-time download of "
        f"text-recognition files (about {size_mb()} MB) from {source_hosts()}. "
        "Your screenshots never leave this PC: the text is read locally, and nothing is uploaded."
    )


READY_AFTER_MS = 1500


def engine_problem() -> str:
    """ "" if the engine starts; else the reason (the real cause when there is one)."""
    try:
        ocr.recognize(Image.new("RGB", (8, 8), "white"))
    except ocr.OcrUnavailable as err:
        cause = err.__cause__
        return f"{cause}" if cause else str(err)
    return ""


class _Signals(QObject):
    progress = Signal(int, int)  # bytes done, bytes total
    finished = Signal(str, str)  # download error ("" if fine), engine problem ("" if it starts)


class _Worker(QRunnable):
    def __init__(self, signals: _Signals) -> None:
        super().__init__()
        self.signals = signals

    def run(self) -> None:
        message = problem = ""
        try:
            ocr_models.download(self.signals.progress.emit)
            problem = engine_problem()
        except ocr_models.ModelDownloadError as err:
            message = str(err)
        except Exception as err:  # noqa: BLE001 - any failure becomes a plain message
            message = f"The download failed ({err}). Copy the files by hand into {ocr_models.model_dir()}"
        self.signals.finished.emit(message, problem)


class OcrSetupDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Set up text recognition")
        self.succeeded = False
        self.finished_download = False
        self.error = ""
        self._signals = _Signals(self)
        self._signals.progress.connect(self._on_progress)
        self._signals.finished.connect(self._on_finished)
        layout = QVBoxLayout(self)
        self.text = QLabel(explanation())
        self.text.setWordWrap(True)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.hide()
        self.status = QLabel("")
        self.status.hide()
        self.buttons = QDialogButtonBox()
        self.download_btn = self.buttons.addButton("Download", QDialogButtonBox.ButtonRole.AcceptRole)
        self.cancel_btn = self.buttons.addButton("Cancel", QDialogButtonBox.ButtonRole.RejectRole)
        self.ok_btn = self.buttons.addButton("OK", QDialogButtonBox.ButtonRole.AcceptRole)
        self.folder_btn = self.buttons.addButton("Open folder", QDialogButtonBox.ButtonRole.ActionRole)
        self.ok_btn.hide()
        self.folder_btn.hide()
        self.ok_btn.clicked.connect(self.accept)
        self.folder_btn.clicked.connect(self._open_folder)
        self.download_btn.clicked.connect(self.start)
        self.cancel_btn.clicked.connect(self.reject)
        for w in (self.text, self.bar, self.status, self.buttons):
            layout.addWidget(w)

    def start(self) -> None:
        self.download_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)  # the download can't be stopped halfway
        self.bar.setValue(0)
        self.bar.show()
        self.status.setText("Starting the download…")
        self.status.show()
        QThreadPool.globalInstance().start(_Worker(self._signals))

    def _on_progress(self, done: int, total: int) -> None:
        self.bar.setValue(int(done * 100 / total) if total else 0)
        if total and done >= total:
            self.status.setText("Unpacking…")  # every file is here; card 93's unpack is running
        else:
            self.status.setText(f"Downloading {done // 1_000_000} of {total // 1_000_000} MB…")

    def _open_folder(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(ocr_models.model_dir())))

    def _show_problem(self, text: str, *, offer_download: bool) -> None:
        """Say what is wrong, inside this dialog (no message box); only Close and Open folder remain."""
        self.text.setText(text)
        self.bar.hide()
        self.status.hide()
        self.download_btn.setVisible(offer_download)
        self.download_btn.setEnabled(offer_download)
        self.folder_btn.show()
        self.cancel_btn.setText("Close")
        self.cancel_btn.setEnabled(True)

    def show_installed_but_broken(self, reason: str) -> None:
        self._show_problem(
            "Text recognition is installed but could not start.\n"
            f"Reason: {reason or 'unknown'}\nFolder: {ocr_models.model_dir()}",
            offer_download=False,
        )

    def show_needs_repair(self, reason: str) -> None:
        """The files are there but the engine fails to load: say so, and offer a fresh download (repair)."""
        self._show_problem(
            "Text recognition needs repair: its files were found but could not start.\n"
            f"Reason: {reason or 'unknown'}\nFolder: {ocr_models.model_dir()}\n"
            "Download the files again to repair it.",
            offer_download=True,
        )

    def _on_finished(self, message: str, problem: str = "") -> None:
        self.finished_download = True
        if message:
            self.error = message
            self.text.setText(message)
            self.bar.hide()
            self.status.hide()
            self.cancel_btn.setText("Close")
            self.cancel_btn.setEnabled(True)
        elif problem:
            self.error = problem
            self._show_problem(
                "The download finished, but text recognition could not start.\n"
                f"Reason: {problem}\nFolder: {ocr_models.model_dir()}",
                offer_download=False,
            )
        else:
            self.succeeded = True
            self.text.setText("Text recognition is ready. Looking for sensitive data now.")
            self.bar.hide()
            self.status.hide()
            self.download_btn.hide()
            self.cancel_btn.hide()
            self.ok_btn.show()
            QTimer.singleShot(READY_AFTER_MS, self.accept)


def ensure_ocr(parent: QWidget | None = None) -> bool:
    """True if text recognition is ready, offering the download first when it is missing."""
    if ocr.available():
        return True
    dialog = OcrSetupDialog(parent)
    if ocr_models.is_installed():  # unpacked already: downloading again would not help
        dialog.show_installed_but_broken(engine_problem())
    dialog.exec()
    return dialog.succeeded


def offer_repair(parent: QWidget | None = None) -> bool:
    """Shared by every caller whose engine raised on load. True if the engine starts (now or after repair).

    Opens the setup dialog in its "needs repair" state. If the repair fails too, the dialog shows one
    message with no download button, and this returns False: callers must not retry on their own.
    """
    problem = engine_problem()
    if not problem:
        return True  # it starts now (a one-off hiccup): nothing to repair
    dialog = OcrSetupDialog(parent)
    dialog.show_needs_repair(problem)
    dialog.exec()
    return dialog.succeeded
