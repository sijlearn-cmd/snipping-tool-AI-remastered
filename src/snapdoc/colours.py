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


def normalise(color: str) -> str:
    """'#E53935' / 'e53935' -> '#e53935'. Raises ValueError for anything that isn't #rrggbb."""
    c = color.strip().lower()
    if not c.startswith("#"):
        c = "#" + c
    if len(c) != 7 or any(ch not in "0123456789abcdef" for ch in c[1:]):
        raise ValueError(f"not a #rrggbb colour: {color!r}")
    return c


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
