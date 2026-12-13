"""What a click landed on: a name and a kind. Data only, no Qt, no Windows code."""

from __future__ import annotations

from dataclasses import dataclass

KINDS = (
    "button",
    "link",
    "drop-down",
    "list item",
    "menu item",
    "menu",
    "tab",
    "check box",
    "option button",
    "text box",
    "other",
)


@dataclass(frozen=True)
class ElementInfo:
    """A control under the pointer. `checked` is its state after the click, read about 0.5 s later (None = not a check box or unknown)."""

    name: str
    kind: str
    container_name: str = ""
    container_kind: str = ""
    is_password: bool = False
    checked: bool | None = None
