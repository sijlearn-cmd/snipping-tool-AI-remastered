"""Design tokens: colours, corner radius, spacing, type scale, style sheet, roles (card 40)."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QLabel

from snapdoc.colours import contrast_ratio
from snapdoc.gui import theme

# Copied from docs/UI_SPEC.md section 6.1: (light, dark).
SPEC = {
    "window": ("#f5f5f5", "#1f1f1f"),
    "panel": ("#ffffff", "#292929"),
    "canvas": ("#ebebeb", "#141414"),
    "hover": ("#ebebeb", "#383838"),
    "pressed": ("#e0e0e0", "#2e2e2e"),
    "text": ("#242424", "#ffffff"),
    "muted": ("#616161", "#adadad"),
    "text_disabled": ("#bdbdbd", "#5c5c5c"),
    "border": ("#d1d1d1", "#666666"),
    "divider": ("#e0e0e0", "#525252"),
    "border_strong": ("#616161", "#adadad"),
    "accent": ("#0f6cbd", "#479ef5"),
    "accent_fill": ("#0f6cbd", "#115ea3"),
    "accent_fill_hover": ("#115ea3", "#0f6cbd"),
    "accent_fill_pressed": ("#0c3b5e", "#0c3b5e"),
    "accent_subtle": ("#ebf3fc", "#082338"),
    "on_accent": ("#ffffff", "#ffffff"),
    "focus": ("#000000", "#ffffff"),
    "success": ("#0e700e", "#54b054"),
    "danger": ("#bc2f32", "#e37d80"),
    "warning": ("#c43501", "#e9835e"),
    "danger_subtle": ("#fdf6f6", "#3f1011"),
}


def test_light_and_dark_have_same_tokens():
    assert theme.LIGHT.keys() == theme.DARK.keys()
    for old in ("window", "panel", "text", "muted", "accent", "border"):
        assert old in theme.LIGHT


def test_token_values_match_spec():
    assert theme.LIGHT == {k: v[0] for k, v in SPEC.items()}
    assert theme.DARK == {k: v[1] for k, v in SPEC.items()}


AA_TEXT = [
    ("text", "window"),
    ("text", "panel"),
    ("muted", "window"),
    ("muted", "panel"),
    ("accent", "window"),
    ("accent", "panel"),
    ("on_accent", "accent_fill"),
    ("accent", "accent_subtle"),
    ("success", "panel"),
    ("danger", "panel"),
    ("warning", "panel"),
    ("danger", "danger_subtle"),
]


@pytest.mark.parametrize("name", ["light", "dark"])
def test_text_pairs_meet_wcag_aa(name):
    t = theme.tokens(name)
    for fg, bg in AA_TEXT:
        assert contrast_ratio(t[fg], t[bg]) >= 4.5, (name, fg, bg)
    assert contrast_ratio(t["border_strong"], t["panel"]) >= 3
    assert contrast_ratio(t["focus"], t["window"]) >= 3


def test_scales_match_spec():
    assert theme.RADIUS == {"control": 4, "overlay": 8}
    assert list(theme.SPACING.values()) == [4, 8, 12, 16, 24]
    assert theme.TYPE_SCALE["caption"] == (12, 400)
    assert theme.TYPE_SCALE["body"] == (14, 400)
    assert theme.TYPE_SCALE["body_strong"] == (14, 600)
    assert theme.TYPE_SCALE["subtitle"] == (20, 600)


@pytest.mark.parametrize("name", ["light", "dark"])
def test_stylesheet_has_no_placeholders_and_uses_radii(name):
    qss = theme.stylesheet(name)
    t = theme.tokens(name)
    assert "$" not in qss
    assert "border-radius: 4px" in qss and "border-radius: 8px" in qss
    assert ":hover" in qss and t["hover"] in qss
    assert ":pressed" in qss and t["pressed"] in qss
    assert ":checked" in qss and t["accent_subtle"] in qss
    assert ":disabled" in qss and t["text_disabled"] in qss
    assert f"border-bottom: 2px solid {t['accent']}" in qss
    for status, token in (("pass", "success"), ("fail", "danger"), ("blocked", "warning")):
        assert f'[status="{status}"]:checked' in qss
        assert t[token] in qss


def test_set_role_sets_property_and_rejects_unknown(qapp):
    label = QLabel("x")
    for role in ("caption", "body_strong", "subtitle", "danger"):
        theme.set_role(label, role)
        assert label.property("role") == role
    with pytest.raises(ValueError):
        theme.set_role(label, "huge")


def test_apply_theme_sets_current_tokens_and_font(qapp):
    theme.apply_theme(qapp, "dark")
    assert theme.current_tokens() == theme.DARK
    assert qapp.font().families()[:2] == ["Segoe UI Variable Text", "Segoe UI"]
    assert qapp.font().pixelSize() == 14
    theme.apply_theme(qapp, "light")
    assert theme.current_tokens() == theme.LIGHT
    qapp.setStyleSheet("")


# ---- card 54: flat buttons, menu chevrons, check-box tick, thin dividers -------------------------

from PySide6.QtCore import QSize, Qt  # noqa: E402
from PySide6.QtGui import QColor  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QCheckBox,
    QHBoxLayout,
    QMenu,
    QPushButton,
    QSplitter,
    QToolButton,
    QWidget,
)

NAMES = ("light", "dark")


def _hold(qapp, name: str, *widgets: QWidget) -> tuple[QWidget, dict[str, str]]:
    """Put widgets in a themed row, show it offscreen and return it with the theme tokens."""
    theme.apply_theme(qapp, name)
    host = QWidget()
    lay = QHBoxLayout(host)
    lay.setContentsMargins(12, 12, 12, 12)
    for w in widgets:
        lay.addWidget(w)
    for w in widgets:
        w.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # the 2 px focus ring has its own test
    host.resize(host.sizeHint().expandedTo(QSize(200, 80)))
    host.show()
    qapp.processEvents()
    return host, theme.current_tokens()


def _px(widget: QWidget, x: int, y: int) -> str:
    img = widget.grab().toImage()
    return QColor(img.pixel(x, y)).name()


def _inset(widget: QWidget, dx: int = 2, dy: int = 2) -> tuple[int, int]:
    """A point just inside the widget's top-left corner (where a border would be), in host pixels."""
    return widget.x() + dx, widget.y() + dy


def _flat_tool_button() -> QToolButton:
    b = QToolButton()
    b.setText("Tool")
    return b


@pytest.mark.parametrize("name", NAMES)
def test_tool_button_flat_at_rest(qapp, name):
    b = _flat_tool_button()
    host, t = _hold(qapp, name, b)
    # The corner is where a 1 px border would be; the pixel next to the left edge, the window colour.
    assert _px(host, b.x(), b.y() + b.height() // 2) == t["window"]
    assert _px(host, b.x() + 3, b.y() + 3) == t["window"]
    b.setDown(True)
    qapp.processEvents()
    assert _px(host, *_inset(b, 3, 3)) == t["pressed"]
    b.setDown(False)
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_tool_button_checked_uses_accent_subtle(qapp, name):
    b = _flat_tool_button()
    b.setCheckable(True)
    b.setChecked(True)
    host, t = _hold(qapp, name, b)
    assert _px(host, *_inset(b, 3, 3)) == t["accent_subtle"]
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_push_button_keeps_border(qapp, name):
    b = QPushButton("Pass")
    host, t = _hold(qapp, name, b)
    assert _px(host, b.x() + b.width() // 2, b.y()) == t["border"]
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_flat_push_button_matches_tool_button(qapp, name):
    p = QPushButton("Tool")
    p.setFlat(True)
    tb = _flat_tool_button()
    host, t = _hold(qapp, name, p, tb)
    assert _px(host, p.x() + p.width() // 2, p.y()) == t["window"]
    assert _px(host, p.x() + 3, p.y() + 3) == t["window"]
    p.setDown(True)
    tb.setDown(True)
    qapp.processEvents()
    assert _px(host, *_inset(p, 3, 3)) == _px(host, *_inset(tb, 3, 3)) == t["pressed"]
    p.setDown(False)
    tb.setDown(False)
    host.close()
    qapp.setStyleSheet("")


def _menu_button(text: str) -> QToolButton:
    b = QToolButton()
    b.setText(text)
    b.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    b.setMenu(QMenu(b))
    return b


@pytest.mark.parametrize("name", NAMES)
def test_menu_button_has_no_corner_triangle(qapp, name):
    withtext = _menu_button("No delay")
    dots = _menu_button("")  # the ⋯ buttons: no label, so no arrow at all
    host, t = _hold(qapp, name, withtext, dots)
    # Corner triangle area (bottom-right of the button) shows no ink on the flat background.
    for b in (withtext, dots):
        x, y = b.x() + b.width() - 5, b.y() + b.height() - 5
        assert _px(host, x, y) == t["window"]

    # The label button has a chevron (some non-background pixel; the line is anti-aliased) in its right-hand part; ⋯ has none.
    def ink(b: QToolButton) -> int:
        img = host.grab().toImage()
        right = range(b.x() + b.width() - 18, b.x() + b.width() - 2)
        return sum(
            1
            for x in right
            for y in range(b.y(), b.y() + b.height())
            if QColor(img.pixel(x, y)).name() != t["window"]
        )

    plain = _flat_tool_button()
    plain.setText("No delay")
    plain.setMinimumWidth(120)
    host2, _ = _hold(qapp, name, plain)
    img2 = host2.grab().toImage()
    plain_ink = sum(
        1
        for x in range(plain.x() + plain.width() - 18, plain.x() + plain.width() - 2)
        for y in range(plain.y(), plain.y() + plain.height())
        if QColor(img2.pixel(x, y)).name() != t["window"]
    )
    assert plain_ink == 0, "a button without a menu shows no chevron"
    assert ink(withtext) > 0, "the label button shows a chevron at its right edge"
    assert ink(dots) == 0
    host2.close()
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_checked_checkbox_shows_tick(qapp, name):
    cb = QCheckBox("Show time")
    cb.setChecked(True)
    host, t = _hold(qapp, name, cb)
    img = host.grab().toImage()
    box = [
        (x, y)
        for x in range(cb.x(), cb.x() + 20)
        for y in range(cb.y(), cb.y() + cb.height())
        if QColor(img.pixel(x, y)).name() == t["accent_fill"]
    ]
    assert box, "the checked box is filled with accent_fill"
    xs = [p[0] for p in box]
    ys = [p[1] for p in box]
    tick = [
        QColor(img.pixel(x, y)).name()
        for x in range(min(xs), max(xs) + 1)
        for y in range(min(ys), max(ys) + 1)
        if QColor(img.pixel(x, y)).name() == t["on_accent"]
    ]
    assert len(tick) >= 4, "a white tick is drawn inside the box"
    assert contrast_ratio(t["on_accent"], t["accent_fill"]) >= 3
    # An unchecked box has no fill and no tick.
    cb.setChecked(False)
    qapp.processEvents()
    img = host.grab().toImage()
    assert all(QColor(img.pixel(x, y)).name() != t["accent_fill"] for x, y in box)
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_splitter_handle_is_thin_line(qapp, name):
    sp = QSplitter(Qt.Orientation.Horizontal)
    sp.addWidget(QWidget())
    sp.addWidget(QWidget())
    sp.resize(200, 60)
    theme.apply_theme(qapp, name)
    t = theme.current_tokens()
    sp.show()
    qapp.processEvents()
    handle = sp.handle(1)
    assert handle.width() >= 4, "keeps a drag area of at least 4 px"
    img = sp.grab().toImage()
    y = sp.height() // 2
    row = [QColor(img.pixel(x, y)).name() for x in range(handle.x(), handle.x() + handle.width())]
    assert row.count(t["divider"]) == 1, "exactly one 1 px divider line"
    sp.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_markup_group_separator_is_one_pixel_divider(qapp, name):
    from snapdoc.gui.markup_bar import _divider

    line = _divider()
    host, t = _hold(qapp, name, line)
    assert line.width() == 1
    assert _px(host, line.x(), line.y() + line.height() // 2) == t["divider"]
    host.close()
    qapp.setStyleSheet("")


@pytest.mark.parametrize("name", NAMES)
def test_focus_ring_is_two_px_focus_colour(qapp, name):
    b = _flat_tool_button()
    host, t = _hold(qapp, name, b)
    b.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    b.setFocus()
    qapp.processEvents()
    assert _px(host, b.x() + b.width() // 2, b.y()) == t["focus"]
    assert _px(host, b.x() + b.width() // 2, b.y() + 1) == t["focus"]
    host.close()
    qapp.setStyleSheet("")


# ---- card 96: "Navy and sky" theme ------------------------------------------------------------------

from PySide6.QtCore import QSettings  # noqa: E402


def test_navy_sky_same_keys():
    assert theme.NAVY_SKY.keys() == theme.LIGHT.keys() == theme.DARK.keys()
    assert theme.tokens("navy_sky") is theme.NAVY_SKY
    assert theme.THEMES == ("light", "dark", "navy_sky", "system")
    assert theme.label("navy_sky") == "Theme: Navy and sky"
    assert theme.display_name("navy_sky") == "Navy and sky"
    assert theme.display_name("dark") == "Dark"


def test_navy_sky_contrast():
    t = theme.NAVY_SKY
    assert (t["accent"], t["accent_fill"]) == ("#0076BC", "#0076BC")
    assert t["accent_fill_pressed"] == "#003057"
    for bg in ("panel", "window"):
        for fg in ("text", "muted", "accent"):
            assert contrast_ratio(t[fg], t[bg]) >= 4.5, (fg, bg)
    for fg, bg in AA_TEXT:
        if (fg, bg) != ("accent", "accent_subtle"):  # an icon colour: needs 3, the card asks 4.3 (below)
            assert contrast_ratio(t[fg], t[bg]) >= 4.5, (fg, bg)
    assert contrast_ratio(t["on_accent"], t["accent_fill"]) >= 4.5
    assert contrast_ratio(t["on_accent"], t["accent_fill_hover"]) >= 4.5
    assert contrast_ratio(t["border_strong"], t["panel"]) >= 3
    assert contrast_ratio(t["focus"], t["window"]) >= 3
    assert contrast_ratio(t["accent"], t["accent_subtle"]) >= 4.3


def test_navy_sky_in_menu_and_saved(qapp, tmp_path):
    from snapdoc.gui.main_window import MainWindow

    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    qs.setValue(theme.SETTINGS_KEY, "navy_sky")
    assert theme.saved_theme(qs) == "navy_sky"
    theme.apply_theme(qapp, "navy_sky")
    assert theme.current_tokens() == theme.NAVY_SKY
    assert "#0076BC" in theme.stylesheet("navy_sky")
    win = MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    actions = {a.text(): a for a in win.theme_menu.actions()}
    assert "Navy and sky" in actions
    assert actions["Navy and sky"].isChecked()  # the saved choice is the one ticked after a restart
    win.close()
    qapp.setStyleSheet("")


def test_unknown_theme_falls_back(tmp_path):
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    qs.setValue(theme.SETTINGS_KEY, "corporate_blue")
    assert theme.saved_theme(qs) == "light"
    assert theme.tokens("corporate_blue") == theme.LIGHT
