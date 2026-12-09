"""'Find sensitive data': run text recognition off the UI thread, show proposals, redact the accepted ones.

The worker only returns data through a signal and never touches a widget. Found text stays in
memory in the `Review`: it is never saved, logged or exported (only black Redact marks are).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMainWindow, QPushButton, QWidget

from snapdoc import ocr
from snapdoc.gui.ocr_setup import ensure_ocr
from snapdoc.imaging.render import render_step
from snapdoc.redaction_review import Review
from snapdoc.sensitive import Finding, find_sensitive

if TYPE_CHECKING:
    from snapdoc.gui.step_editor import StepEditor

LOOKING = "Looking for sensitive data…"
NONE_FOUND = "No sensitive data found on this step"
UNAVAILABLE = "Text recognition isn't installed"
FAILED = "Couldn't look for sensitive data on this step"


class _Signals(QObject):
    done = Signal(int, str, str, object)  # token, step id, outcome ("ok"/"unavailable"/"error"), findings


class _Worker(QRunnable):
    def __init__(self, signals: _Signals, token: int, step_id: str, img) -> None:
        super().__init__()
        self.signals, self.token, self.step_id, self.img = signals, token, step_id, img

    def run(self) -> None:
        outcome, findings = "ok", []
        try:
            findings = find_sensitive(ocr.recognize(self.img))
        except ocr.OcrUnavailable:
            outcome = "unavailable"
        except Exception:  # noqa: BLE001 - any engine failure becomes a short message; never include text
            outcome = "error"
        self.signals.done.emit(self.token, self.step_id, outcome, findings)


class RedactionFlow(QObject):
    redactionsAccepted = Signal(list)  # black Redact marks, to be added as ONE undo step
    finished = Signal()  # a search ended (tests wait on it)

    def __init__(self, editor: StepEditor) -> None:
        super().__init__(editor)
        self.editor = editor
        self.review: Review | None = None
        self.last_message = ""
        self._token = 0
        self._signals = _Signals(self)
        self._signals.done.connect(self._on_done)
        self.bar = self._make_bar()
        self.bar.hide()
        self.action = editor.markup_bar.more_btn.menu().addAction("Find sensitive data")
        self.action.triggered.connect(self.find)
        editor.preview.overlayClicked.connect(self._toggle)

    def _make_bar(self) -> QWidget:
        bar = QWidget(self.editor)
        row = QHBoxLayout(bar)
        row.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel("")
        self.redact_btn = QPushButton("Redact selected")
        self.dismiss_btn = QPushButton("Dismiss")
        self.redact_btn.clicked.connect(self.redact)
        self.dismiss_btn.clicked.connect(self.drop)
        row.addWidget(self.label, 1)
        row.addWidget(self.redact_btn)
        row.addWidget(self.dismiss_btn)
        return bar

    def _say(self, message: str) -> None:
        self.last_message = message
        win = self.editor.window()
        if isinstance(win, QMainWindow):
            win.statusBar().showMessage(message, 8000)

    # ---------- find ----------
    def find(self) -> None:
        step = self.editor.step
        if step is None:
            return
        self.drop()
        if not ocr.available() and not ensure_ocr(self.editor):
            self._say(UNAVAILABLE)
            self.finished.emit()
            return
        self._token += 1
        self._say(LOOKING)
        # Redactions already on the step are applied; no operations, so boxes are in original pixels.
        img = render_step(step, apply_operations=False)
        QThreadPool.globalInstance().start(_Worker(self._signals, self._token, step.id, img))

    def _on_done(self, token: int, step_id: str, outcome: str, findings: list[Finding]) -> None:
        current = self.editor.step
        if token == self._token and current is not None and current.id == step_id:
            if outcome == "unavailable":
                self._say(UNAVAILABLE)
            elif outcome == "error":
                self._say(FAILED)
            elif not findings:
                self._say(NONE_FOUND)
            else:
                self.review = Review(step_id, findings)
                self.editor.markup_bar.put_tool_down()
                self._say("")
                self._show()
        self.finished.emit()

    # ---------- review ----------
    def _show(self) -> None:
        review = self.review
        if review is None:
            return
        done, total = review.counts()
        self.label.setText(f"Sensitive data: {done} of {total} selected")
        self.redact_btn.setEnabled(done > 0)
        self.bar.show()
        self.editor.preview.set_overlay(
            [
                (p.finding.x, p.finding.y, p.finding.w, p.finding.h, p.finding.label, p.accepted)
                for p in review.proposals
            ]
        )

    def _toggle(self, i: int) -> None:
        if self.review is not None and 0 <= i < len(self.review.proposals):
            self.review.toggle(i)
            self._show()

    def redact(self) -> None:
        review = self.review
        marks = review.to_marks() if review else []
        self.drop()
        if marks:
            self.redactionsAccepted.emit(marks)

    def drop(self) -> None:
        """Forget the proposals (Dismiss, another step, or a new search). A late worker answer is ignored."""
        self._token += 1
        self.review = None
        self.bar.hide()
        self.editor.preview.set_overlay([])
