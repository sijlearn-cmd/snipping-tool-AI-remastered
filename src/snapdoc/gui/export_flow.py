"""Export dialog: ask where to save, run the exporter, explain errors, open the result."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import fields
from pathlib import Path

from PySide6.QtCore import QSettings, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QWidget,
)

from snapdoc import APP_NAME
from snapdoc.document import Document
from snapdoc.export import export as export_report
from snapdoc.export.common import DEFAULT_TITLE, safe_filename
from snapdoc.export.image_quality import DEFAULT_QUALITY, QUALITIES
from snapdoc.export.templates import ReportTemplate
from snapdoc.gui.quality_menu import format_size

FORMATS = {
    "docx": (".docx", "Word document (*.docx)"),
    "pdf": (".pdf", "PDF (*.pdf)"),
    "html": (".html", "Web page (*.html)"),
    "md": (".md", "Markdown (*.md)"),
    "json": (".json", "JSON data (*.json)"),
}

FORMAT_LABELS = {"docx": "Word", "pdf": "PDF", "html": "HTML", "md": "Markdown", "json": "JSON"}
LAST_FORMAT_KEY = "export/last_format"
DEFAULT_FORMAT = "docx"

# Our choice: Outlook's default attachment limit is 20 MB (Gmail's is 25 MB). Decimal MB, as file sizes show in Explorer.
EMAIL_LIMIT_BYTES = 20_000_000
# Markdown and JSON write the screenshots untouched into an images folder, so the quality choice doesn't apply.
ORIGINAL_KINDS = ("md", "json")


def last_format(qs: QSettings) -> str:
    """The format the Export button uses; Word if nothing (or something unknown) is saved."""
    kind = str(qs.value(LAST_FORMAT_KEY, DEFAULT_FORMAT))
    return kind if kind in FORMATS else DEFAULT_FORMAT


def remember_format(qs: QSettings, kind: str) -> None:
    """Save `kind` as the Export button's format (unknown kinds are ignored)."""
    if kind in FORMATS:
        qs.setValue(LAST_FORMAT_KEY, kind)


def size_message(path: str, kind: str, quality_id: str) -> str:
    """'Exported report.pdf, 2.4 MB (Standard)' for the status bar."""
    if kind in ORIGINAL_KINDS:
        label = "original screenshots"
    else:
        label = QUALITIES.get(quality_id, QUALITIES[DEFAULT_QUALITY]).label.split(" (")[0]
    size = format_size(Path(path).stat().st_size).removeprefix("≈ ")
    return f"Exported {Path(path).name}, {size} ({label})"


class SizeNotice(QWidget):
    """Non-blocking 'file too big to email' bar (sits in the status bar; never a modal dialog)."""

    reexportRequested = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.label = QLabel()
        self.reexport_btn = QPushButton("Re-export at Standard")
        self.reexport_btn.setObjectName("reexport_standard")
        self.close_btn = QPushButton("×")
        self.close_btn.setObjectName("size_notice_close")
        self.close_btn.setToolTip("Dismiss")
        self.close_btn.setFixedWidth(28)
        row = QHBoxLayout(self)
        row.setContentsMargins(6, 0, 6, 0)
        for w in (self.label, self.reexport_btn, self.close_btn):
            row.addWidget(w)
        self.reexport_btn.clicked.connect(self.reexportRequested)
        self.close_btn.clicked.connect(self.hide)
        self.hide()

    def show_for(self, path: str, kind: str, quality_id: str) -> None:
        """Show the notice if the exported file is over the limit; hide it otherwise."""
        size = Path(path).stat().st_size
        if size <= EMAIL_LIMIT_BYTES:
            self.hide()
            return
        text = f"This file is {size / 1_000_000:.0f} MB, which may be too big to email."
        can_shrink = kind not in ORIGINAL_KINDS and quality_id != DEFAULT_QUALITY
        if not can_shrink:
            text += " Try fewer steps or crop the screenshots."
        self.label.setText(text)
        self.reexport_btn.setVisible(can_shrink)
        self.show()


def _ask_options(
    parent: QWidget,
    doc: Document,
    kind: str,
    templates: dict[str, ReportTemplate],
    on_settings_changed: Callable[[], None] | None,
) -> str | None:
    """Show the Export dialog; on OK copy its settings into `doc.settings`. Returns the chosen format, or None."""
    from snapdoc.gui.export_dialog import ExportDialog  # lazy: export_dialog imports this module

    dialog = ExportDialog(doc.settings, templates, kind, parent)
    if not dialog.exec():
        return None
    choice = dialog.choice()
    if choice is None:
        return None
    chosen_kind, new = choice
    for f in fields(new):  # the same object the side panel edits, so update it in place
        setattr(doc.settings, f.name, getattr(new, f.name))
    if on_settings_changed:
        on_settings_changed()
    return chosen_kind


def _confirm_left_out(parent: QWidget, count: int) -> bool:
    """Warn that `count` steps with a missing screenshot won't be in the report. True = export anyway."""
    steps = "1 step" if count == 1 else f"{count} steps"
    reason = "its screenshot file is" if count == 1 else "their screenshot files are"
    box = QMessageBox(QMessageBox.Warning, APP_NAME, "", parent=parent)
    box.setText(f"{steps} will be left out of the report because {reason} missing.")
    go = box.addButton("Export anyway", QMessageBox.AcceptRole)
    box.setDefaultButton(box.addButton(QMessageBox.Cancel))
    box.exec()
    return box.clickedButton() is go


def run_export(
    parent: QWidget,
    doc: Document,
    kind: str,
    template: ReportTemplate,
    qs: QSettings,
    base_dir: Path,
    path: str | None = None,
    templates: dict[str, ReportTemplate] | None = None,
    on_settings_changed: Callable[[], None] | None = None,
) -> str | None:
    """Returns the saved path, or None if cancelled or failed (the user has been told why).

    Shows the Export dialog first (format + report options), then the save dialog. Pass `path` to skip
    both (used to re-export to the same file). A successful export remembers the format."""
    if not doc.steps:
        QMessageBox.information(parent, APP_NAME, "Capture at least one screenshot first.")
        return None
    if doc.hidden and not _confirm_left_out(parent, len(doc.hidden)):
        return None
    if path is None:
        templates = templates or {doc.settings.template: template}
        chosen = _ask_options(parent, doc, kind, templates, on_settings_changed)
        if chosen is None:
            return None
        kind = chosen
        template = templates.get(doc.settings.template, template)
    ext, label = FORMATS[kind]
    out_dir = Path(qs.value("last_export_dir", str(base_dir)))
    out_dir.mkdir(parents=True, exist_ok=True)
    default = out_dir / (safe_filename(doc.settings.title or DEFAULT_TITLE) + ext)
    if path is None:
        path, _ = QFileDialog.getSaveFileName(parent, f"Export {kind.upper()}", str(default), label)
    if not path:
        return None
    if not path.lower().endswith(ext):
        path += ext
    QApplication.setOverrideCursor(Qt.WaitCursor)
    try:
        export_report(kind, doc.steps, doc.settings, path, template)
    except PermissionError:
        QMessageBox.warning(
            parent, APP_NAME, "Couldn't save — is that file open in another program? Close it and try again."
        )
        return None
    except Exception as e:
        QMessageBox.critical(parent, APP_NAME, f"Export failed:\n{e}")
        return None
    finally:
        QApplication.restoreOverrideCursor()
    remember_format(qs, kind)
    qs.setValue("last_export_dir", str(Path(path).parent))
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))
    return path
