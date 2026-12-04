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
