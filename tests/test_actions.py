"""Tests for the data-driven toolbar builder (gui/actions.py, card 43)."""

from __future__ import annotations

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QSpinBox, QToolBar, QToolButton, QWidget

from snapdoc.gui.actions import ActionSpec, build_toolbar


def _noop(*_a):
    pass


@pytest.fixture
def host(qtbot):
    w = QWidget()
    qtbot.addWidget(w)
    return w, QToolBar(w)


def _kinds(tb: QToolBar) -> list[str]:
    out = []
    for a in tb.actions():
        widget = tb.widgetForAction(a)
        if a.isSeparator():
            out.append("|")
        elif widget is not None and widget.objectName() == "toolbar_spacer":
            out.append("<>")
        else:
            out.append(a.objectName())
    return out


def test_group_change_adds_separator(host):
    w, tb = host
    specs = [
        ActionSpec("a", "A", group="one"),
        ActionSpec("b", "B", group="one"),
        ActionSpec("c", "C", group="two"),
    ]
    build_toolbar(tb, w, specs, {"a": _noop, "b": _noop, "c": _noop})
    assert _kinds(tb) == ["a", "b", "|", "c"]


def test_align_right_adds_spacer(host):
    w, tb = host
    specs = [
        ActionSpec("a", "A", group="one"),
        ActionSpec("b", "B", group="two", align_right=True),
        ActionSpec("c", "C", group="two", align_right=True),
        ActionSpec("d", "D", group="three", align_right=True),
    ]
    build_toolbar(tb, w, specs, {k: _noop for k in "abcd"})
    assert _kinds(tb) == ["a", "<>", "b", "c", "|", "d"]  # one spacer, no separator next to it


def test_menu_spec_builds_menu_button(host):
    w, tb = host
    specs = [
        ActionSpec("more", "More", menu=("x", "-", "y"), text_beside=False),
        ActionSpec("x", "X"),
        ActionSpec("y", "Y"),
    ]
    acts = build_toolbar(tb, w, specs, {"x": _noop, "y": _noop})
    assert _kinds(tb) == ["more"]  # x and y live in the menu, not on the bar
    menu = acts["more"].menu()
    assert [a.objectName() or "-" for a in menu.actions()] == ["x", "-", "y"]
    assert menu.actions()[1].isSeparator()
    button = tb.widgetForAction(acts["more"])
    assert isinstance(button, QToolButton)
    assert button.popupMode() == QToolButton.ToolButtonPopupMode.InstantPopup


def test_menu_can_hold_a_widget(host):
    w, tb = host
    spin = QSpinBox()
    acts = build_toolbar(tb, w, [ActionSpec("opts", "Opts", menu=("spin",))], {}, {"spin": spin})
    assert acts["opts"].menu().actions()[0].defaultWidget() is spin


def test_text_beside_icon(host):
    w, tb = host
    specs = [ActionSpec("a", "A"), ActionSpec("m", "M", text_beside=False)]
    acts = build_toolbar(tb, w, specs, {"a": _noop, "m": _noop})
    assert tb.widgetForAction(acts["a"]).toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextBesideIcon
    assert tb.widgetForAction(acts["m"]).toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly
    assert tb.widgetForAction(acts["a"]).focusPolicy() == Qt.FocusPolicy.TabFocus


def test_missing_handler_raises(host):
    w, tb = host
    with pytest.raises(KeyError):
        build_toolbar(tb, w, [ActionSpec("a", "A")], {})


def test_default_icon_colour_comes_from_theme(host, monkeypatch):
    from snapdoc.gui import actions, theme

    seen = []
    monkeypatch.setattr(actions.icons, "icon", lambda name, color: seen.append(color) or QIcon())
    w, tb = host
    build_toolbar(tb, w, [ActionSpec("a", "A", icon="new")], {"a": _noop})
    assert seen == [theme.current_tokens()["text"]]
