"""Toolbar buttons as data.

Each button is one ActionSpec line; `build_toolbar` turns the list into Qt actions
and connects each to the handler with the same id. To add a button:
1. add an ActionSpec to MAIN_TOOLBAR (main_window.py) with a new id (`group` decides where separators
   go; `menu` turns it into a drop-down of other spec ids; `split` makes it a split button),
2. add a method and map the id to it in MainWindow._handlers().
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMenu, QSizePolicy, QToolBar, QToolButton, QWidget, QWidgetAction

from snapdoc.gui import icons, theme


@dataclass(frozen=True)
class ActionSpec:
    id: str
    text: str
    tip: str = ""  # "Name: what it does (Key)"
    shortcut: str = ""
    checkable: bool = False
    icon: str = ""  # a name from gui/icons.py
    group: str = ""  # a separator goes in wherever the group changes
    align_right: bool = False  # this and every later button sit at the right edge
    text_beside: bool = True  # False = icon only (the tooltip is then the only label)
    split: bool = False  # with `menu`: clicking the button runs the action, the arrow part opens the menu
    accent: bool = False  # the one primary button (property accent="true", filled by the theme)
    menu: tuple[str, ...] = ()  # ids of other specs (or widgets) shown in a drop-down; "-" = separator


def _menu_for(
    spec: ActionSpec, owner: QWidget, made: dict[str, QAction], widgets: dict[str, QWidget]
) -> QMenu:
    menu = QMenu(owner)
    for item in spec.menu:
        if item == "-":
            menu.addSeparator()
        elif item in widgets:
            wa = QWidgetAction(menu)
            wa.setDefaultWidget(widgets[item])
            menu.addAction(wa)
        else:
            menu.addAction(made[item])
    return menu


def build_toolbar(
    toolbar: QToolBar,
    owner: QWidget,
    specs: list[ActionSpec],
    handlers: dict[str, Callable],
    widgets: dict[str, QWidget] | None = None,
    icon_color: str = "",
) -> dict[str, QAction]:
    """Create one QAction per spec. A spec named in another spec's `menu` goes into that drop-down
    instead of the bar; a `widgets` entry named in a `menu` is placed there in a QWidgetAction."""
    widgets = widgets or {}
    color = icon_color or theme.current_tokens()["text"]
    in_menu = {item for spec in specs for item in spec.menu}
    actions: dict[str, QAction] = {}
    for spec in specs:
        a = QAction(spec.text, owner)
        a.setObjectName(spec.id)
        a.setToolTip(spec.tip or spec.text)
        if spec.icon:
            a.setIcon(icons.icon(spec.icon, color))
        a.setCheckable(spec.checkable)
        if spec.shortcut:
            a.setShortcut(QKeySequence(spec.shortcut))
        handler = handlers.get(spec.id)
        if handler is None and not spec.menu:
            raise KeyError(f"No handler for toolbar action {spec.id!r}")
        if handler is not None:
            (a.toggled if spec.checkable else a.triggered).connect(handler)
        actions[spec.id] = a

    previous: ActionSpec | None = None
    spacer_added = False
    for spec in specs:
        if spec.id in in_menu:
            continue
        a = actions[spec.id]
        if spec.align_right and not spacer_added:
            spacer = QWidget()
            spacer.setObjectName("toolbar_spacer")
            spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            toolbar.addWidget(spacer)
            spacer_added = True
        elif previous is not None and spec.group != previous.group:
            toolbar.addSeparator()
        if spec.menu:
            a.setMenu(_menu_for(spec, owner, actions, widgets))
        toolbar.addAction(a)
        button = toolbar.widgetForAction(a)
        if isinstance(button, QToolButton):
            button.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            button.setToolButtonStyle(
                Qt.ToolButtonStyle.ToolButtonTextBesideIcon
                if spec.text_beside
                else Qt.ToolButtonStyle.ToolButtonIconOnly
            )
            if spec.accent:
                button.setProperty("accent", "true")
            if spec.menu:
                button.setPopupMode(
                    QToolButton.ToolButtonPopupMode.MenuButtonPopup
                    if spec.split
                    else QToolButton.ToolButtonPopupMode.InstantPopup
                )
        previous = spec
    return actions


def retint(actions: dict[str, QAction], specs: list[ActionSpec], color: str) -> None:
    """Redraw every icon in `color` (called when the theme changes)."""
    for spec in specs:
        if spec.icon and spec.id in actions:
            actions[spec.id].setIcon(icons.icon(spec.icon, color))
