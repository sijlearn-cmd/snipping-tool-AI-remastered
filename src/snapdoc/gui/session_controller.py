"""Owns the open Document: new / open / load, and autosave (debounced while typing).

Emits `opened` whenever a different Document becomes active, so the window can
show it. Nothing here builds widgets; dialogs are only used to ask and to warn.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QSettings, QTimer, Signal
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget

from snapdoc import APP_NAME, session
from snapdoc.document import Document
from snapdoc.model import ReportSettings

# Report fields remembered between app runs (QSettings keys are "report_defaults/<field>").
# Never the title, watermark or step data: those belong to one report.
REMEMBERED_FIELDS = ("tester", "environment", "header_text", "footer_text")
DEFAULTS_PREFIX = "report_defaults/"

SAVE_DELAY_MS = 400  # wait this long after typing stops before autosaving


class SessionController(QObject):
    opened = Signal(object)  # Document
    status = Signal(str)

    def __init__(self, parent: QWidget, base_dir: Path, qs: QSettings):
        super().__init__(parent)
        self.parent_widget = parent
        self.base_dir = base_dir
        self.qs = qs
        self.doc: Document | None = None
        # Restarted on every keystroke, fires once typing pauses.
        self._timer = QTimer(self, singleShot=True, interval=SAVE_DELAY_MS)
        self._timer.timeout.connect(self.save)

    def start(self) -> None:
        """Reopen the last session, or start a new one."""
        last = self.qs.value("last_session", "")
        if last and session.is_session_dir(Path(last)):
            self.load(Path(last))
        else:
            self.new()

    def new(self) -> None:
        self.flush()
        carry = self.doc.settings if self.doc else self.remembered_settings()
        self.doc = Document.new(self.base_dir, carry_over=carry)
        self.save()
        self.opened.emit(self.doc)

    def remembered_settings(self) -> ReportSettings:
        """Tester, environment, header and footer saved by an earlier app run."""
        s = ReportSettings()
        for name in REMEMBERED_FIELDS:
            setattr(s, name, str(self.qs.value(DEFAULTS_PREFIX + name, "")))
        return s

    def _remember(self, s: ReportSettings) -> None:
        for name in REMEMBERED_FIELDS:
            self.qs.setValue(DEFAULTS_PREFIX + name, getattr(s, name))

    def confirm_new(self) -> None:
        if self.doc and self.doc.steps:
            answer = QMessageBox.question(
                self.parent_widget,
                APP_NAME,
                "Start a new session?\nThe current one is saved and can be reopened with Open Session.",
            )
            if answer != QMessageBox.Yes:
                return
        self.new()

    def open_dialog(self) -> None:
        d = QFileDialog.getExistingDirectory(
            self.parent_widget, "Open a session folder", str(self.base_dir / "sessions")
        )
        if not d:
            return
        if not session.is_session_dir(Path(d)):
            QMessageBox.warning(self.parent_widget, APP_NAME, "That folder isn't a SnapDoc session.")
            return
        self.load(Path(d))

    def load(self, folder: Path) -> None:
        self.flush()
        try:
            self.doc = Document.open(folder)
        except session.SessionError as e:
            QMessageBox.warning(self.parent_widget, APP_NAME, f"Couldn't open session:\n{e}")
            return self.new()
        self.qs.setValue("last_session", str(folder))
        self.opened.emit(self.doc)
        if self.doc.missing_files:
            self.status.emit(
                f"{len(self.doc.missing_files)} screenshot file(s) are missing. "
                "Those steps are hidden but kept."
            )

    # ---------- autosave ----------
    def schedule_save(self) -> None:
        """Save soon (used while typing, so we don't write the file on every key)."""
        self._timer.start()

    def cancel_pending(self) -> None:
        self._timer.stop()

    def flush(self) -> None:
        """Write any pending autosave right now."""
        if self._timer.isActive():
            self.save()

    def save(self) -> None:
        self._timer.stop()
        if not self.doc:
            return
        try:
            self.doc.save()
        except OSError as e:
            # Don't interrupt the user with a dialog on every autosave; the status bar is enough.
            self.status.emit(f"Autosave failed: {e}")
            return
        self.qs.setValue("last_session", str(self.doc.folder))
        self._remember(self.doc.settings)
