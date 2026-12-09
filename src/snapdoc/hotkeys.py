"""Capture hotkeys as data: actions, presets, parsing, clash checks. No Qt, no pynput.

Keys are strings in Qt's portable text form ("Shift+F10"), so the GUI can hand
them straight to ``QKeySequence``. Saved in QSettings under ``hotkeys/<action>``.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import combinations

ACTIONS: dict[str, str] = {
    "full": "Full screen",
    "region": "Region",
    "repeat_region": "Repeat region",
    "window": "Window",
    "record": "Start or stop recording",
}

PRESETS: dict[str, dict[str, str]] = {
    "fkeys": {
        "full": "F9",
        "region": "F10",
        "repeat_region": "Shift+F10",
        "window": "F11",
        "record": "F8",
    },
    "printscreen": {
        "full": "Print",
        "region": "Shift+Print",
        "repeat_region": "Ctrl+Shift+Print",
        "window": "Alt+Print",
        "record": "Ctrl+Print",
    },
    "ctrl_shift_digits": {
        "full": "Ctrl+Shift+1",
        "region": "Ctrl+Shift+2",
        "repeat_region": "Ctrl+Shift+3",
        "window": "Ctrl+Shift+4",
        "record": "Ctrl+Shift+5",
    },
}
DEFAULT_PRESET = "fkeys"

_MODIFIER_ORDER = ("Ctrl", "Alt", "Shift", "Meta")
_MODIFIER_ALIASES = {
    "ctrl": "Ctrl",
    "control": "Ctrl",
    "alt": "Alt",
    "shift": "Shift",
    "meta": "Meta",
    "win": "Meta",
    "windows": "Meta",
    "cmd": "Meta",
}
_NAMED_KEYS = {
    "print": "Print",
    "pause": "Pause",
    "insert": "Insert",
    "delete": "Delete",
    "home": "Home",
    "end": "End",
    "pgup": "PgUp",
    "pgdown": "PgDown",
    "space": "Space",
    "tab": "Tab",
    "esc": "Esc",
    "return": "Return",
    "backspace": "Backspace",
}
_FKEY = re.compile(r"f([1-9]|1\d|2[0-4])")
_PYNPUT_NAMES = {
    "Print": "print_screen",
    "PgUp": "page_up",
    "PgDown": "page_down",
    "Esc": "esc",
    "Return": "enter",
}
_PYNPUT_MODS = {"Ctrl": "<ctrl>", "Alt": "<alt>", "Shift": "<shift>", "Meta": "<cmd>"}


@dataclass(frozen=True)
class Hotkey:
    """Modifiers (in Ctrl, Alt, Shift, Meta order) plus one key."""

    modifiers: tuple[str, ...]
    key: str

    @property
    def text(self) -> str:
        return "+".join((*self.modifiers, self.key))


def _normal_key(token: str) -> str | None:
    low = token.lower()
    if _FKEY.fullmatch(low):
        return "F" + low[1:]
    if low in _NAMED_KEYS:
        return _NAMED_KEYS[low]
    if len(token) == 1 and token.isalnum() and token.isascii():
        return token.upper()
    return None


def parse(text: str) -> Hotkey | None:
    """Read "shift+f10" style text; None if it is not one key plus optional modifiers."""
    if not text or not text.strip():
        return None
    mods: set[str] = set()
    key: str | None = None
    for raw in text.split("+"):
        token = raw.strip()
        if not token:
            return None
        mod = _MODIFIER_ALIASES.get(token.lower())
        if mod:
            mods.add(mod)
            continue
        found = _normal_key(token)
        if found is None or key is not None:
            return None
        key = found
    if key is None:
        return None
    return Hotkey(tuple(m for m in _MODIFIER_ORDER if m in mods), key)


def duplicates(bindings: Mapping[str, Hotkey]) -> list[tuple[str, str]]:
    """Pairs of actions that share the same key, in ACTIONS order."""
    ordered = [a for a in ACTIONS if a in bindings] + [a for a in bindings if a not in ACTIONS]
    return [(a, b) for a, b in combinations(ordered, 2) if bindings[a] == bindings[b]]


_WINDOWS_MEANINGS = {
    "F10": "F10 also opens the menu bar in most apps.",
    "Shift+F10": "Shift+F10 also opens the context menu in most apps.",
    "F11": "F11 also toggles full screen in browsers and many apps.",
    "Alt+F4": "Alt+F4 closes the front window in Windows.",
    "F1": "F1 opens help in most apps.",
    "F5": "F5 refreshes in browsers and many apps.",
    "F12": "F12 opens developer tools in browsers.",
    "Alt+Tab": "Alt+Tab switches windows in Windows.",
    "Ctrl+Esc": "Ctrl+Esc opens the Start menu in Windows.",
}


def windows_warning(hotkey: Hotkey) -> str | None:
    """A plain sentence if Windows or common apps already use this key, else None."""
    return _WINDOWS_MEANINGS.get(hotkey.text)


def to_pynput(hotkey: Hotkey) -> str:
    """pynput GlobalHotKeys form, e.g. "<shift>+<f10>"."""
    key = _PYNPUT_NAMES.get(hotkey.key, hotkey.key.lower())
    if len(key) > 1:
        key = f"<{key}>"
    return "+".join([*(_PYNPUT_MODS[m] for m in hotkey.modifiers), key])


def load(values: Mapping[str, str]) -> dict[str, Hotkey]:
    """Bindings for every action; missing or unreadable values use the default preset."""
    out: dict[str, Hotkey] = {}
    for action in ACTIONS:
        parsed = parse(str(values.get(action, "")))
        fallback = parse(PRESETS[DEFAULT_PRESET][action])
        assert fallback is not None
        out[action] = parsed or fallback
    return out


def dump(bindings: Mapping[str, Hotkey]) -> dict[str, str]:
    """Text form for QSettings keys ``hotkeys/<action>``."""
    return {action: hk.text for action, hk in bindings.items()}
