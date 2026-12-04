"""Export dialog: ask where to save, run the exporter, explain errors, open the result."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSettings, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox, QWidget

from snapdoc import APP_NAME
from snapdoc.document import Document
from snapdoc.export import export as export_report
from snapdoc.export.common import DEFAULT_TITLE, safe_filename
from snapdoc.export.templates import ReportTemplate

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


def last_format(qs: QSettings) -> str:
    """The format the Export button uses; Word if nothing (or something unknown) is saved."""
    kind = str(qs.value(LAST_FORMAT_KEY, DEFAULT_FORMAT))
    return kind if kind in FORMATS else DEFAULT_FORMAT


def remember_format(qs: QSettings, kind: str) -> None:
    """Save `kind` as the Export button's format (unknown kinds are ignored)."""
    if kind in FORMATS:
        qs.setValue(LAST_FORMAT_KEY, kind)


def run_export(
    parent: QWidget, doc: Document, kind: str, template: ReportTemplate, qs: QSettings, base_dir: Path
) -> str | None:
    """Returns the saved path, or None if cancelled or failed (the user has been told why)."""
    if not doc.steps:
        QMessageBox.information(parent, APP_NAME, "Capture at least one screenshot first.")
        return None
    ext, label = FORMATS[kind]
    out_dir = Path(qs.value("last_export_dir", str(base_dir)))
    out_dir.mkdir(parents=True, exist_ok=True)
    default = out_dir / (safe_filename(doc.settings.title or DEFAULT_TITLE) + ext)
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
    qs.setValue("last_export_dir", str(Path(path).parent))
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))
    return path
