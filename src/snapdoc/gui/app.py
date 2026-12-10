"""Entry point for the desktop app (`snapdoc` command / `python -m snapdoc` / SnapDoc.exe).

snapdoc                      start the app
snapdoc --self-test FOLDER   export a sample report to FOLDER and exit (checks an install works)
"""

from __future__ import annotations

import logging
import sys
import traceback
from pathlib import Path

from snapdoc import APP_NAME, __version__, session

log = logging.getLogger("snapdoc")


def setup_logging(base_dir: Path) -> Path:
    """Write errors to Documents/SnapDoc/snapdoc.log.

    The installed app has no console window, so without a log file an error
    would vanish without a trace. The log is what a customer sends with a bug report.
    """
    base_dir.mkdir(parents=True, exist_ok=True)
    log_path = base_dir / "snapdoc.log"
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    log.addHandler(handler)  # SnapDoc's own logger, so it works even if logging is already set up
    log.setLevel(logging.INFO)
    if sys.stderr is None:  # windowed .exe: stray prints/warnings would otherwise crash
        sys.stderr = open(log_path, "a", encoding="utf-8")  # noqa: SIM115
    if sys.stdout is None:
        sys.stdout = sys.stderr
    return log_path


def install_crash_handler(log_path: Path) -> None:
    """Show unexpected errors in a dialog (and the log) instead of silently closing."""

    def handler(exc_type, exc, tb):
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        log.error("Unhandled error:\n%s", text)
        from PySide6.QtWidgets import QApplication, QMessageBox

        if QApplication.instance():
            QMessageBox.critical(
                None, APP_NAME, f"Something went wrong:\n{exc}\n\nDetails were saved to:\n{log_path}"
            )

    sys.excepthook = handler


def self_test(folder: str) -> int:
    from snapdoc.selftest import run

    try:
        for p in run(folder):
            print(f"Wrote {p}")
    except Exception:
        log.exception("Self-test failed")
        traceback.print_exc()
        return 1
    return 0


def main() -> None:
    log_path = setup_logging(session.default_base_dir())
    args = sys.argv[1:]
    if args[:1] == ["--self-test"]:
        sys.exit(self_test(args[1] if len(args) > 1 else "snapdoc-self-test"))
    if args[:1] == ["--version"]:
        print(f"{APP_NAME} {__version__}")
        sys.exit(0)

    # Qt is imported here, not at the top, so --self-test works without a display.
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication

    from snapdoc.gui import backdrop, theme
    from snapdoc.gui.main_window import MainWindow
    from snapdoc.gui.qt_utils import pil_to_pixmap
    from snapdoc.icon import draw_icon

    log.info("Starting %s %s", APP_NAME, __version__)
    install_crash_handler(log_path)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setWindowIcon(QIcon(pil_to_pixmap(draw_icon(256))))
    theme.apply_theme(app, theme.saved_theme(QSettings(APP_NAME, APP_NAME)))  # before the window shows
    w = MainWindow()
    backdrop.apply_mica(w)  # Windows 11 only; a no-op elsewhere
    w.show()
    sys.exit(app.exec())  # the event loop: waits for clicks/keys until the window closes


if __name__ == "__main__":
    main()
