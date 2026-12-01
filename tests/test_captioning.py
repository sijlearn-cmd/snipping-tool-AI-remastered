"""Caption suggestions from window titles (snapdoc/captioning.py)."""

from __future__ import annotations

import pytest

from snapdoc.captioning import MAX_CAPTION, suggest_caption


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
