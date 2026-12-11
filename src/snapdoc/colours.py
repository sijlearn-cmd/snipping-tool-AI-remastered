"""Mark colours: the fixed palettes and a short "recently used" list (no Qt).

The colour bar in the step editor shows PALETTE and HIGHLIGHT_PALETTE as one-click swatches.
RecentColours remembers the last colours the tester picked, newest first, so they can be
reused in one click; the GUI saves `to_list()` in QSettings and restores it with `from_list()`.
"""

from __future__ import annotations

from collections.abc import Iterable

# Strong outline colours for Box / Ellipse / Line / Arrow (first one is the default red).
PALETTE: tuple[str, ...] = (
    "#e53935",  # red
    "#fb8c00",  # orange
    "#fdd835",  # yellow
    "#43a047",  # green
    "#1e88e5",  # blue
    "#8e24aa",  # purple
    "#000000",  # black
    "#ffffff",  # white
)

# Light fill colours for the Highlight tool (drawn see-through over text).
HIGHLIGHT_PALETTE: tuple[str, ...] = (
    "#ffeb3b",  # yellow
    "#76ff03",  # green
    "#ff4081",  # pink
    "#40c4ff",  # blue
)

# Names shown as tooltips / accessible names, so colour is never the only cue (WCAG 1.4.1).
COLOUR_NAMES: dict[str, str] = {
    "#e53935": "Red",
    "#fb8c00": "Orange",
    "#fdd835": "Yellow",
    "#43a047": "Green",
    "#1e88e5": "Blue",
    "#8e24aa": "Purple",
    "#000000": "Black",
    "#ffffff": "White",
    "#ffeb3b": "Highlight yellow",
    "#76ff03": "Highlight green",
    "#ff4081": "Highlight pink",
    "#40c4ff": "Highlight blue",
}

# Width choices offered for line-like tools: (label, pixels). Medium is the default (Style.width).
WIDTH_PRESETS: tuple[tuple[str, int], ...] = (
    ("Thin", 2),
    ("Medium", 4),
    ("Thick", 6),
    ("Extra thick", 10),
)

_LINE_TOOLS = frozenset({"box", "ellipse", "line", "arrow", "badge", "text"})
_WIDTH_TOOLS = frozenset({"box", "ellipse", "line", "arrow", "highlight"})

# A highlighter tip is wide: the width menu's line widths (2/4/6/10) are scaled up, so Medium (4) = 18 px.
MARKER_WIDTH_SCALE = 4.5


def marker_width(line_width: int) -> int:
    """Highlighter stroke width in screenshot pixels for a width-menu choice (4 -> 18, 6 -> 27)."""
    return max(1, round(line_width * MARKER_WIDTH_SCALE))


def normalise(color: str) -> str:
    """'#E53935' / 'e53935' -> '#e53935'. Raises ValueError for anything that isn't #rrggbb."""
    c = color.strip().lower()
    if not c.startswith("#"):
        c = "#" + c
    if len(c) != 7 or any(ch not in "0123456789abcdef" for ch in c[1:]):
        raise ValueError(f"not a #rrggbb colour: {color!r}")
    return c


def colour_name(color: str) -> str:
    """Friendly name for a palette colour ("Red"), else its upper-case hex ("#123ABC")."""
    c = normalise(color)
    return COLOUR_NAMES.get(c, c.upper())


def palette_for(tool_id: str) -> tuple[str, ...]:
    """The swatches a tool offers: highlight palette, line palette, or none (select/redact/crop)."""
    if tool_id == "highlight":
        return HIGHLIGHT_PALETTE
    return PALETTE if tool_id in _LINE_TOOLS else ()


def uses_width(tool_id: str) -> bool:
    """True for tools whose thickness the tester can choose (outlines, lines and the highlighter pen)."""
    return tool_id in _WIDTH_TOOLS


def width_label(width: int) -> str:
    """ "Medium" for a preset width, otherwise "7 px"."""
    for label, px in WIDTH_PRESETS:
        if px == width:
            return label
    return f"{width} px"


class RecentColours:
    """The last few colours used, newest first, no duplicates, all lower-case."""

    def __init__(self, max: int = 8):  # noqa: A002 - the card names it `max`
        self.max = max
        self._items: list[str] = []

    def use(self, color: str) -> None:
        """Put `color` at the front (moving it if it's already in the list)."""
        c = normalise(color)
        if c in self._items:
            self._items.remove(c)
        self._items.insert(0, c)
        del self._items[self.max :]

    def to_list(self) -> list[str]:
        return list(self._items)

    @classmethod
    def from_list(cls, items: Iterable[object] | None, max: int = 8) -> RecentColours:  # noqa: A002
        """Rebuild from saved data, skipping anything that isn't a valid colour."""
        rc = cls(max)
        for item in reversed(list(items or [])):  # oldest first, so the newest ends up in front
            try:
                rc.use(str(item))
            except ValueError:
                continue
        return rc

    def __len__(self) -> int:
        return len(self._items)


def _linear(channel: int) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _luminance(color: str) -> float:
    c = normalise(color)
    r, g, b = (_linear(int(c[i : i + 2], 16)) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    """WCAG 2.x contrast ratio (1.0 to 21.0) between two #rrggbb colours; order doesn't matter.

    Uses the "relative luminance" formula from https://www.w3.org/TR/WCAG21/#dfn-relative-luminance.
    Raises ValueError for anything that isn't #rrggbb.
    """
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
