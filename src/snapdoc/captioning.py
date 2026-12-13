"""Suggest a step caption from the front window's title or a clicked control. No Qt here.

Example: "Checkout – My Shop - Google Chrome" becomes "Checkout – My Shop".
A button named "Add to Cart" becomes `Click “Add to Cart”` (`click_caption`).
"""

from __future__ import annotations

from snapdoc.sensitive import DETECTORS
from snapdoc.ui_element import ElementInfo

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


# Caption templates by kind of control. {n} is the quoted name, {c} the quoted container name.
CLICK_WORDING: dict[str, str] = {
    "button": "Click {n}",
    "link": "Click {n}",
    "drop-down": "Open the {n} drop-down",
    "list item": "Select {n}",
    "menu item": "Choose {n}",
    "menu": "Open the {n} menu",
    "tab": "Open the {n} tab",
    "check box": "Tick {n}",
    "option button": "Choose {n}",
    "text box": "Click in the {n} box",
    "other": "Click {n}",
}
# Used when the control sits inside a named container (an item in a list or a menu).
IN_CONTAINER_WORDING: dict[str, str] = {
    "list item": "Select {n} from {c}",
    "menu item": "Choose {n} from the {c} menu",
}
# With no usable name (or a hidden one) the kind is used instead.
NAMELESS_WORDING: dict[str, str] = {
    "link": "Click the link",
    "button": "Click the button",
    "drop-down": "Open the drop-down",
    "list item": "Select an item",
    "menu item": "Choose a menu item",
    "menu": "Open the menu",
    "tab": "Open the tab",
    "check box": "Tick the check box",
    "option button": "Choose the option",
    "text box": "Click in the box",
}
PASSWORD_CAPTION = "Click in the password box"
FALLBACK_CLICK = "Click here"


def _tidy(name: str) -> str:
    """Join whitespace and swap straight quotes for curly ones (opening, then closing)."""
    text = " ".join((name or "").split())
    out: list[str] = []
    opening = True
    for ch in text:
        if ch == '"':
            out.append("\u201c" if opening else "\u201d")
            opening = not opening
        else:
            out.append(ch)
    return "".join(out)


def _is_sensitive(text: str) -> bool:
    for det in DETECTORS:
        for m in det.pattern.finditer(text):
            if det.check is None or det.check(m.group()):
                return True
    return False


def _usable(name: str) -> str:
    """The tidied name, or "" when it is empty or looks like personal data."""
    text = _tidy(name)
    return "" if not text or _is_sensitive(text) else text


def _trim(text: str) -> str:
    if len(text) > MAX_CAPTION:
        text = text[: MAX_CAPTION - 1].rstrip() + "\u2026"
    return text


def _quote(text: str) -> str:
    return f"\u201c{text}\u201d"


def _describe(el: ElementInfo, nameless: str) -> str:
    """The caption for `el`, or `nameless` when it has no name. Empty `nameless` means no caption."""
    if el.is_password:
        return PASSWORD_CAPTION
    name = _usable(el.name)
    if not name:
        if _tidy(el.name):  # a hidden (sensitive) name: say the kind, never the text
            return NAMELESS_WORDING.get(el.kind, nameless)
        return nameless
    container = _usable(el.container_name)
    template = CLICK_WORDING.get(el.kind, CLICK_WORDING["other"])
    if container and el.kind in IN_CONTAINER_WORDING:
        template = IN_CONTAINER_WORDING[el.kind]
    elif el.kind == "check box" and el.checked is False:  # unticked now, so the click unticked it
        template = "Untick {n}"
    return _trim(template.format(n=_quote(name), c=_quote(container)))


def click_caption(el: ElementInfo | None) -> str:
    """A test-step caption for a clicked control. "Click here" when there is no name."""
    if el is None:
        return FALLBACK_CLICK
    return _describe(el, FALLBACK_CLICK)


def focus_caption(el: ElementInfo | None) -> str:
    """The same wording for a hotkey capture. "" when there is no name."""
    if el is None:
        return ""
    return _describe(el, "")
