"""Light / dark / system colour theme for the app window (GUI only — exports never change).

A theme is just a dict of colour *tokens* (window, panel, text, ...). One Qt stylesheet (QSS,
Qt's version of CSS) is filled in from that dict, so adding a theme means adding one dict.
The choice is saved in QSettings and applied at start-up (gui/app.py).
"""

from __future__ import annotations

from string import Template

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication

THEMES = ("light", "dark", "system")  # the order the toolbar button cycles through
SETTINGS_KEY = "theme"

LIGHT = {
    "window": "#f5f6f8",
    "panel": "#ffffff",
    "text": "#1f2328",
    "muted": "#5f6670",
    "accent": "#2f6fdb",
    "border": "#d0d4da",
}
DARK = {
    "window": "#1e1f22",
    "panel": "#2b2d31",
    "text": "#e6e7e9",
    "muted": "#a0a4ab",
    "accent": "#5b9cff",
    "border": "#44474d",
}

# $name placeholders (not {name}) because QSS itself uses { } for its blocks.
QSS = Template("""
QWidget { background: $window; color: $text; }
QToolTip { background: $panel; color: $text; border: 1px solid $border; }
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox, QListWidget, QListView,
QAbstractItemView, QScrollArea, QGraphicsView, QGroupBox, QMenu {
    background: $panel; color: $text; border: 1px solid $border; border-radius: 4px;
}
QGroupBox { margin-top: 1.2em; padding: 12px; border-radius: 8px; }  /* panel look: 12 px padding, 8 px corners */
QGroupBox::title { subcontrol-origin: margin; left: 12px; color: $muted; }
QAbstractItemView::item:selected, QMenu::item:selected { background: $accent; color: #ffffff; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid $accent;
}
QPushButton, QToolButton { background: $panel; color: $text; border: 1px solid $border;
    border-radius: 4px; padding: 3px 8px; }
QPushButton:hover, QToolButton:hover { border-color: $accent; }
QPushButton:checked, QToolButton:checked { background: $accent; color: #ffffff; }
QToolBar { background: $window; border: none; border-bottom: 1px solid $border; spacing: 4px; }
QStatusBar, QStatusBar QLabel { color: $muted; }
QSplitter::handle { background: $border; }
QCheckBox, QRadioButton, QLabel { background: transparent; }
QCheckBox::indicator { width: 13px; height: 13px; border: 1px solid $muted; border-radius: 3px;
    background: $panel; }
QCheckBox::indicator:checked { background: $accent; border-color: $accent; }
""")


def _system_is_dark() -> bool:
    return QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark


def tokens(name: str) -> dict[str, str]:
    """The colour tokens for a theme name. 'system' follows the OS; unknown names fall back to light."""
    if name == "system":
        return DARK if _system_is_dark() else LIGHT
    return DARK if name == "dark" else LIGHT


def stylesheet(name: str) -> str:
    return QSS.substitute(tokens(name))


def apply_theme(app: QApplication, name: str) -> None:
    app.setStyle("Fusion")  # the same base look on every OS, so the stylesheet looks the same too
    app.setStyleSheet(stylesheet(name))


def saved_theme(qs: QSettings) -> str:
    name = str(qs.value(SETTINGS_KEY, "system"))
    return name if name in THEMES else "light"


def label(name: str) -> str:
    """Text for the toolbar button, e.g. 'Theme: Dark'."""
    return f"Theme: {name.capitalize()}"


def cycle_theme(qs: QSettings) -> str:
    """Toolbar handler: switch to the next theme, apply it now, remember it. Returns the button text."""
    name = THEMES[(THEMES.index(saved_theme(qs)) + 1) % len(THEMES)]
    qs.setValue(SETTINGS_KEY, name)
    app = QApplication.instance()
    if isinstance(app, QApplication):
        apply_theme(app, name)
    return label(name)
