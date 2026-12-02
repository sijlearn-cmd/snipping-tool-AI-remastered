"""Toolbar buttons as data.

Each button is one ActionSpec line; `build_toolbar` turns the list into Qt actions
and connects each to the handler with the same id. To add a button:
1. add an ActionSpec to MAIN_TOOLBAR (main_window.py) with a new id,
2. add a method and map the id to it in MainWindow._handlers().
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QToolBar, QWidget

from snapdoc.gui import icons


@dataclass(frozen=True)
class ActionSpec:
    id: str
    text: str
    tip: str = ""
    shortcut: str = ""
    checkable: bool = False
    separator_before: bool = False
    icon: str = ""  # a name from gui/icons.py


def build_toolbar(
    toolbar: QToolBar,
    owner: QWidget,
    specs: list[ActionSpec],
    handlers: dict[str, Callable],
    widgets: dict[str, QWidget] | None = None,
    icon_color: str = "",
) -> dict[str, QAction]:
    """Create one QAction per spec. `widgets` puts extra widgets (e.g. a spin box) after an action id."""
    actions: dict[str, QAction] = {}
    for spec in specs:
        if spec.separator_before:
            toolbar.addSeparator()
        a = QAction(spec.text, owner)
        a.setObjectName(spec.id)
        a.setToolTip(spec.tip or spec.text)
        if spec.icon:
            a.setIcon(icons.icon(spec.icon, icon_color or "#888888"))
        a.setCheckable(spec.checkable)
        if spec.shortcut:
            a.setShortcut(QKeySequence(spec.shortcut))
        handler = handlers.get(spec.id)
        if handler is None:
            raise KeyError(f"No handler for toolbar action {spec.id!r}")
        (a.toggled if spec.checkable else a.triggered).connect(handler)
        toolbar.addAction(a)
        actions[spec.id] = a
        if widgets and spec.id in widgets:
            toolbar.addWidget(widgets[spec.id])
    return actions


def retint(actions: dict[str, QAction], specs: list[ActionSpec], color: str) -> None:
    """Redraw every icon in `color` (called when the theme changes)."""
    for spec in specs:
        if spec.icon and spec.id in actions:
            actions[spec.id].setIcon(icons.icon(spec.icon, color))
