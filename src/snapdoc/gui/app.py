"""Entry point for the desktop app (`snapdoc` command / `python -m snapdoc`)."""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from snapdoc import APP_NAME, session
from snapdoc.gui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    session.default_base_dir().mkdir(parents=True, exist_ok=True)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())  # the event loop: waits for clicks/keys until the window closes


if __name__ == "__main__":
    main()
