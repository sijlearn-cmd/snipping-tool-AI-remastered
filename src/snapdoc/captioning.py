"""Suggest a step caption from the front window's title. No Qt here.

Example: "Checkout – My Shop - Google Chrome" becomes "Checkout – My Shop".
"""

from __future__ import annotations

MAX_CAPTION = 80

# The browser name only adds noise to a caption. Both hyphen and em dash are used.
BROWSER_SUFFIXES = (
    "Google Chrome",
    "Mozilla Firefox",
    "Microsoft Edge",
    "Brave",
)
SEPARATORS = (" - ", " — ", " – ")


def suggest_caption(title: str | None) -> str:
    """A tidy caption from a window title: browser name removed, trimmed, at most 80 characters.

    Returns "" for a missing or blank title, so the caller can always use the result.
    """
    text = " ".join((title or "").split())  # also turns tabs/newlines into single spaces
    for name in BROWSER_SUFFIXES:
        for sep in SEPARATORS:
            if text.endswith(sep + name):
                text = text[: -len(sep + name)].strip()
                break
    if len(text) > MAX_CAPTION:
        text = text[: MAX_CAPTION - 1].rstrip() + "…"
    return text
