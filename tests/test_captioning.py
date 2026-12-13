"""Caption suggestions from window titles (snapdoc/captioning.py)."""

from __future__ import annotations

import pytest

from snapdoc.captioning import MAX_CAPTION, click_caption, focus_caption, suggest_caption
from snapdoc.ui_element import ElementInfo


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Checkout - Google Chrome", "Checkout"),
        ("Login page — Mozilla Firefox", "Login page"),
        ("Orders - Admin - Microsoft Edge", "Orders - Admin"),
        ("Search – Brave", "Search"),
        ("Brave new world - Notepad", "Brave new world - Notepad"),  # not a browser suffix
        ("Untitled - Notepad", "Untitled - Notepad"),
    ],
)
def test_browser_suffix_is_stripped(title, expected):
    assert suggest_caption(title) == expected


@pytest.mark.parametrize("title", [None, "", "   ", "\t\n"])
def test_missing_or_blank_title_gives_empty_caption(title):
    assert suggest_caption(title) == ""


def test_whitespace_is_tidied():
    assert suggest_caption("  My   app \n window  ") == "My app window"


def test_very_long_title_is_cut_to_the_limit():
    caption = suggest_caption("x" * 500 + " - Google Chrome")
    assert len(caption) == MAX_CAPTION
    assert caption.endswith("…")


def test_title_at_the_limit_is_kept_whole():
    assert suggest_caption("y" * MAX_CAPTION) == "y" * MAX_CAPTION


def test_button_caption():
    assert click_caption(ElementInfo("Add to Cart", "button")) == "Click \u201cAdd to Cart\u201d"


def test_dropdown_and_list_item():
    assert click_caption(ElementInfo("Size", "drop-down")) == "Open the \u201cSize\u201d drop-down"
    el = ElementInfo("Large", "list item", container_name="Size", container_kind="drop-down")
    assert click_caption(el) == "Select \u201cLarge\u201d from \u201cSize\u201d"


@pytest.mark.parametrize(
    ("el", "expected"),
    [
        (ElementInfo("Add to Cart", "button"), "Click \u201cAdd to Cart\u201d"),
        (ElementInfo("Order history", "link"), "Click \u201cOrder history\u201d"),
        (ElementInfo("Size", "drop-down"), "Open the \u201cSize\u201d drop-down"),
        (
            ElementInfo("Large", "list item", "Size", "list"),
            "Select \u201cLarge\u201d from \u201cSize\u201d",
        ),
        (
            ElementInfo("Save as", "menu item", "File", "menu"),
            "Choose \u201cSave as\u201d from the \u201cFile\u201d menu",
        ),
        (ElementInfo("Shipping", "tab"), "Open the \u201cShipping\u201d tab"),
        (
            ElementInfo("I agree to the terms", "check box", checked=True),
            "Tick \u201cI agree to the terms\u201d",
        ),
        (ElementInfo("Express delivery", "option button"), "Choose \u201cExpress delivery\u201d"),
        (ElementInfo("Email", "text box"), "Click in the \u201cEmail\u201d box"),
        (ElementInfo("Password", "text box", is_password=True), "Click in the password box"),
        (ElementInfo("", "button"), "Click here"),
    ],
)
def test_wording_table(el, expected):
    assert click_caption(el) == expected


def test_untick_when_checked():
    el = ElementInfo("I agree", "check box", checked=False)  # state after the click
    assert click_caption(el).startswith("Untick")


def test_sensitive_name_dropped():
    assert click_caption(ElementInfo("jane@example.com", "link")) == "Click the link"
    assert "jane" not in focus_caption(ElementInfo("jane@example.com", "text box"))


def test_password_box():
    el = ElementInfo("Password", "text box", is_password=True)
    assert click_caption(el) == "Click in the password box"
    assert "Password" not in focus_caption(el)


def test_no_name_fallbacks():
    for el in (None, ElementInfo("", "button"), ElementInfo("   ", "link")):
        assert click_caption(el) == "Click here"
        assert focus_caption(el) == ""


def test_long_name_trimmed():
    out = click_caption(ElementInfo("x" * 200, "button"))
    assert len(out) <= MAX_CAPTION
    assert out.endswith("\u2026")


def test_name_is_tidied():
    out = click_caption(ElementInfo('Say  "hi"\n now', "button"))
    assert out == "Click \u201cSay \u201chi\u201d now\u201d"
