"""Offer the one-time text-recognition download (ADR 0004) the first time it is needed.

`ensure_ocr(parent)` returns True when text recognition can run. The download runs on a worker
thread; the worker only reports through signals and never touches a widget.
"""

from __future__ import annotations

from urllib.parse import urlparse

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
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


class _Signals(QObject):
    progress = Signal(int, int)  # bytes done, bytes total
    finished = Signal(str)  # "" on success, else the plain error message


class _Worker(QRunnable):
    def __init__(self, signals: _Signals) -> None:
        super().__init__()
        self.signals = signals

    def run(self) -> None:
        message = ""
        try:
            ocr_models.download(self.signals.progress.emit)
        except ocr_models.ModelDownloadError as err:
            message = str(err)
        except Exception as err:  # noqa: BLE001 - any failure becomes a plain message
            message = f"The download failed ({err}). Copy the files by hand into {ocr_models.model_dir()}"
        self.signals.finished.emit(message or "")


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
        self.buttons = QDialogButtonBox()
        self.download_btn = self.buttons.addButton("Download", QDialogButtonBox.ButtonRole.AcceptRole)
        self.cancel_btn = self.buttons.addButton("Cancel", QDialogButtonBox.ButtonRole.RejectRole)
        self.download_btn.clicked.connect(self.start)
        self.cancel_btn.clicked.connect(self.reject)
        for w in (self.text, self.bar, self.buttons):
            layout.addWidget(w)

    def start(self) -> None:
        self.download_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)  # the download can't be stopped halfway
        self.bar.setValue(0)
        self.bar.show()
        QThreadPool.globalInstance().start(_Worker(self._signals))

    def _on_progress(self, done: int, total: int) -> None:
        self.bar.setValue(int(done * 100 / total) if total else 0)

    def _on_finished(self, message: str) -> None:
        self.finished_download = True
        if not message:
            self.succeeded = True
            self.accept()
            return
        self.error = message
        self.text.setText(message)
        self.bar.hide()
        self.cancel_btn.setText("Close")
        self.cancel_btn.setEnabled(True)


def ensure_ocr(parent: QWidget | None = None) -> bool:
    """True if text recognition is ready, offering the download first when it is missing."""
    if ocr.available():
        return True
    dialog = OcrSetupDialog(parent)
    dialog.exec()
    return dialog.succeeded
