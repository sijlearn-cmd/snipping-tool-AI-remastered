"""'Find sensitive data': run text recognition off the UI thread, show proposals, redact the accepted ones.

The worker only returns data through a signal and never touches a widget. Found text stays in
memory in the `Review`: it is never saved, logged or exported (only black Redact marks are).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMainWindow, QPushButton, QWidget

from snapdoc import ocr
from snapdoc.gui.ocr_setup import ensure_ocr, offer_repair
from snapdoc.imaging.render import render_step
from snapdoc.model import Step
from snapdoc.redaction_review import Review, summary
from snapdoc.sensitive import Finding, find_sensitive

if TYPE_CHECKING:
    from snapdoc.gui.step_editor import StepEditor

LOOKING = "Looking for sensitive data…"
NONE_FOUND = "No sensitive data found on this step"
UNAVAILABLE = "Text recognition isn't installed"
FAILED = "Couldn't look for sensitive data on this step"
ALL_ACTION = "Find sensitive data on all steps"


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
    allRedactionsAccepted = Signal(
        list
    )  # [(step id, marks)]: the owner adds each as one undo step, autosaves once
    progress = Signal(int, int)  # "Checking step i of n"
    finished = Signal()  # a search ended (tests wait on it)

    def __init__(self, editor: StepEditor) -> None:
        super().__init__(editor)
        self.editor = editor
        self.review: Review | None = None
        self.last_message = ""
        self._token = 0
        # All-steps mode. The owner of the editor sets the two callables (they know the document and the list).
        self.steps_provider: Callable[[], list[Step]] | None = None
        self.goto_step: Callable[[str], None] | None = None
        self._all: dict[str, Review] | None = None  # step id -> review, only steps with findings
        self._queue: list[Step] = []
        self._checked = 0
        self._searching = False
        self._pending = False  # a one-step search is running
        self._signals = _Signals(self)
        self._signals.done.connect(self._on_done)
        self.bar = self._make_bar()
        self.bar.hide()
        self.action = editor.markup_bar.more_btn.menu().addAction("Find sensitive data")
        self.action.triggered.connect(self.find)
        self.all_action = editor.markup_bar.more_btn.menu().addAction(ALL_ACTION)
        self.all_action.triggered.connect(self.find_all)
        editor.preview.overlayClicked.connect(self._toggle)
        bar = editor.markup_bar  # the shield button and Ctrl+Shift+D
        bar.findRequested.connect(self.find)
        bar.findAllRequested.connect(self.find_all)
        self.sync_enabled()

    def sync_enabled(self) -> None:
        """The shield button works only with a step selected and no search running."""
        busy = self._pending or self._searching
        self.editor.markup_bar.find_btn.setEnabled(self.editor.step is not None and not busy)

    def _make_bar(self) -> QWidget:
        bar = QWidget(self.editor)
        row = QHBoxLayout(bar)
        row.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel("")
        self.redact_btn = QPushButton("Redact selected")
        self.dismiss_btn = QPushButton("Dismiss")
        self.redact_btn.clicked.connect(self.redact)
        self.dismiss_btn.clicked.connect(self.clear)
        self.cancel_btn = QPushButton("Cancel")
        self.redact_all_btn = QPushButton("Redact all selected")
        self.next_btn = QPushButton("Next step ›")
        self.cancel_btn.clicked.connect(self.cancel)
        self.redact_all_btn.clicked.connect(self.redact_all)
        self.next_btn.clicked.connect(self.next_step)
        row.addWidget(self.label, 1)
        for b in (self.cancel_btn, self.redact_btn, self.redact_all_btn, self.next_btn, self.dismiss_btn):
            row.addWidget(b)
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
        self.clear()
        if not ocr.available() and not ensure_ocr(self.editor):
            self._say(UNAVAILABLE)
            self.finished.emit()
            return
        self._token += 1
        self._say(LOOKING)
        # Redactions already on the step are applied; no operations, so boxes are in original pixels.
        img = render_step(step, apply_operations=False)
        self._pending = True
        self.sync_enabled()
        QThreadPool.globalInstance().start(_Worker(self._signals, self._token, step.id, img))

    def _on_done(self, token: int, step_id: str, outcome: str, findings: list[Finding]) -> None:
        if token == self._token and self._pending:
            self._pending = False
            self.sync_enabled()
        if self._searching:
            self._on_done_all(token, step_id, outcome, findings)
            return
        current = self.editor.step
        if token == self._token and current is not None and current.id == step_id:
            if outcome == "unavailable":
                offer_repair(self.editor)  # found but would not load: open the setup dialog once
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
        self._buttons(single=True)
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
            self._show_all() if self._all is not None else self._show()

    def redact(self) -> None:
        review = self.review
        marks = review.to_marks() if review else []
        self.clear()
        if marks:
            self.redactionsAccepted.emit(marks)

    def _buttons(self, single: bool = False, searching: bool = False) -> None:
        """Which bar buttons show: one step, a running all-steps search, or the all-steps review."""
        reviewing = not single and not searching
        self.redact_btn.setVisible(single)
        self.cancel_btn.setVisible(searching)
        self.redact_all_btn.setVisible(reviewing)
        self.next_btn.setVisible(reviewing)
        self.dismiss_btn.setVisible(not searching)

    def drop(self) -> None:
        """The editor changed step. One-step proposals go; an all-steps review follows to the new step."""
        QTimer.singleShot(0, self.sync_enabled)  # the editor sets its step after calling this
        if self._all is not None and not self._searching:
            QTimer.singleShot(0, self._sync_current)  # the editor sets its step after calling this
            return
        self.clear()

    def clear(self) -> None:
        """Forget every proposal (Dismiss, Redact, or a new search). A late worker answer is ignored."""
        self._token += 1
        self._all, self._queue, self._searching = None, [], False
        self._pending = False
        self.review = None
        self.sync_enabled()
        self.bar.hide()
        self.editor.preview.set_overlay([])

    # ---------- all steps ----------
    def find_all(self) -> None:
        steps = self.steps_provider() if self.steps_provider else []
        if not steps:
            return
        self.clear()
        if not ocr.available() and not ensure_ocr(self.editor):
            self._say(UNAVAILABLE)
            self.finished.emit()
            return
        self.editor.markup_bar.put_tool_down()
        self._queue, self._all, self._checked, self._searching = list(steps), {}, 0, True
        self._buttons(searching=True)
        self.bar.show()
        self.sync_enabled()
        self._start_next()

    def _start_next(self) -> None:
        step = self._queue[self._checked]
        self._token += 1
        text = f"Checking step {self._checked + 1} of {len(self._queue)}…"
        self.label.setText(text)
        self._say(text)
        self.progress.emit(self._checked + 1, len(self._queue))
        if self._token and self._searching:  # a progress slot may have cancelled
            img = render_step(step, apply_operations=False)
            QThreadPool.globalInstance().start(_Worker(self._signals, self._token, step.id, img))

    def _on_done_all(self, token: int, step_id: str, outcome: str, findings: list[Finding]) -> None:
        if token != self._token or self._all is None or step_id != self._queue[self._checked].id:
            return  # cancelled or replaced: a late answer is ignored
        if outcome == "unavailable":
            offer_repair(self.editor)  # same shared helper as the single-step search
            self._say(UNAVAILABLE)
            self.clear()
            self.finished.emit()
            return
        if outcome == "ok" and findings:
            self._all[step_id] = Review(step_id, findings)
        self._checked += 1
        if self._checked < len(self._queue):
            self._start_next()
        else:
            self._finish_search()

    def cancel(self) -> None:
        """Stop reading more steps; the ones already checked keep their proposals."""
        if self._searching:
            self._token += 1
            self._finish_search()

    def _finish_search(self) -> None:
        self._searching = False
        self.sync_enabled()
        if not self._all:
            self._say(NONE_FOUND)
            self.clear()
        else:
            self._say("")
            first = next(s.id for s in self._queue if s.id in self._all)
            self._go(first)
            self._sync_current()
        self.finished.emit()

    def _go(self, step_id: str) -> None:
        if self.goto_step is not None:
            self.goto_step(step_id)

    def _sync_current(self) -> None:
        """Show the proposals of the step now in the editor (none if it had no findings)."""
        if self._all is None or self._searching:
            return
        step = self.editor.step
        self.review = self._all.get(step.id) if step else None
        self._show_all()

    def _show_all(self) -> None:
        if self._all is None:
            return
        found, with_findings, selected = summary(self._all.values())
        self.label.setText(f"Sensitive data: {found} found on {with_findings} of {len(self._queue)} steps")
        self.redact_all_btn.setEnabled(selected > 0)
        self.next_btn.setEnabled(with_findings > 0)
        self._buttons()
        self.bar.show()
        review = self.review
        self.editor.preview.set_overlay(
            [
                (p.finding.x, p.finding.y, p.finding.w, p.finding.h, p.finding.label, p.accepted)
                for p in (review.proposals if review else [])
            ]
        )

    def next_step(self) -> None:
        """Go to the next step (in step order, wrapping) that has findings."""
        if not self._all:
            return
        ids = [s.id for s in self._queue]
        here = self.editor.step.id if self.editor.step and self.editor.step.id in ids else ids[0]
        order = ids[ids.index(here) + 1 :] + ids[: ids.index(here) + 1]
        target = next((i for i in order if i in self._all), None)
        if target is not None:
            self._go(target)
            self._sync_current()

    def redact_all(self) -> None:
        batch = [(sid, r.to_marks()) for sid, r in (self._all or {}).items()]
        batch = [(sid, marks) for sid, marks in batch if marks]
        self.clear()
        if batch:
            self.allRedactionsAccepted.emit(batch)
