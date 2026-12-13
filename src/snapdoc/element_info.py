"""Which control is under the pointer, or has the keyboard focus? Windows only, no Qt.

Uses Windows UI Automation (the interface screen readers use) through `comtypes`. On other systems,
on any error, and when the app is too slow, both functions return None. They never raise.
Only a control's name, kind, password flag and check-box state are read: never its value or typed text
(ADR 0006).

The UI Automation layer is injectable (`uia=`), so tests fake it and run on any OS.
"""

from __future__ import annotations

import sys
import threading
import time
from typing import Any

from snapdoc.ui_element import ElementInfo

# UIA control type id -> a kind from `ui_element.KINDS`. Data: add a line to support another control.
CONTROL_KINDS: dict[int, str] = {
    50000: "button",
    50002: "check box",
    50003: "drop-down",  # combo box
    50004: "text box",  # edit
    50005: "link",  # hyperlink
    50007: "list item",
    50009: "menu",
    50011: "menu item",
    50013: "option button",  # radio button
    50019: "tab",  # tab item
    50031: "button",  # split button
}

# Controls a list item, menu item or tab may sit inside: UIA type id -> kind of the container.
CONTAINER_KINDS: dict[int, str] = {
    50003: "drop-down",
    50009: "menu",
    50010: "menu",  # menu bar
    50018: "tab",  # tab strip
}
CONTAINED_KINDS = ("list item", "menu item", "tab")
# Nameless elements of these kinds borrow the name of the clickable control around them.
BORROW_NAME_KINDS = ("other", "check box", "option button", "button", "link")
# Kinds a nameless inner element may borrow its name from (see `_named_ancestor`).
CLICKABLE_KINDS = (
    "button",
    "link",
    "drop-down",
    "list item",
    "menu item",
    "tab",
    "check box",
    "option button",
)
MAX_PARENTS = 3
DEFAULT_TIMEOUT_S = 0.3
PASSWORD_KIND = "text box"
# A click straight on a page, pane, window, title bar or group is a click on empty space, not on a control.
# Their names are the page or window title or a section label, which captions must not use (ADR 0006).
TITLE_NAMED_TYPES = frozenset({50026, 50030, 50032, 50033, 50037})  # group, document, window, pane, title bar
RETRY_PAUSE_S = 0.05


def element_at(
    x: int, y: int, timeout_s: float = DEFAULT_TIMEOUT_S, platform: str | None = None, uia: Any = None
) -> ElementInfo | None:
    """The control at this desktop point (physical pixels), or None if unknown, unsupported or too slow."""
    return _run(lambda backend: backend.element_from_point(x, y), timeout_s, platform, uia)


def focused_element(
    timeout_s: float = DEFAULT_TIMEOUT_S, platform: str | None = None, uia: Any = None
) -> ElementInfo | None:
    """The control that has the keyboard focus, or None if unknown, unsupported or too slow."""
    return _run(lambda backend: backend.focused_element(), timeout_s, platform, uia)


def _run(find: Any, timeout_s: float, platform: str | None, uia: Any) -> ElementInfo | None:
    """Run the lookup on its own short-lived thread so a slow app cannot freeze SnapDoc."""
    if (platform or sys.platform) != "win32":
        return None
    result: list[ElementInfo | None] = []

    def work() -> None:
        try:
            result.append(_read(find, uia))
        except Exception:
            result.append(None)

    thread = threading.Thread(target=work, name="uia-lookup", daemon=True)
    thread.start()
    thread.join(timeout_s)
    return result[0] if result else None


def _read(find: Any, uia: Any) -> ElementInfo | None:
    if uia is not None:
        return _ask(find, uia)
    com = _ComInit()  # COM must be started on the thread that uses it
    try:
        return _ask(find, _ComUia())
    finally:
        com.close()


def _ask(find: Any, backend: Any) -> ElementInfo | None:
    """Ask once; if the answer is blank, ask again. Browsers build their accessibility tree on the first question."""
    info = _describe(find(backend))
    if info is not None and not info.name and info.kind == "other":
        time.sleep(RETRY_PAUSE_S)
        info = _describe(find(backend)) or info
    return info


def control_chain(
    x: int, y: int, timeout_s: float = 1.0, platform: str | None = None, uia: Any = None
) -> list[tuple[int, str]]:
    """For the probe's --debug: (UIA control type id, name) of the element at a point and up to 3 parents. [] if unknown."""
    if (platform or sys.platform) != "win32":
        return []
    result: list[list[tuple[int, str]]] = []

    def work() -> None:
        def walk(backend: Any) -> list[tuple[int, str]]:
            chain: list[tuple[int, str]] = []
            element = backend.element_from_point(x, y)
            for _ in range(MAX_PARENTS + 1):
                if element is None or element.is_password:
                    break
                chain.append((int(element.control_type), str(element.name or "")))
                element = element.parent_element
            return chain

        try:
            if uia is not None:
                result.append(walk(uia))
                return
            com = _ComInit()
            try:
                result.append(walk(_ComUia()))
            finally:
                com.close()
        except Exception:
            result.append([])

    thread = threading.Thread(target=work, name="uia-chain", daemon=True)
    thread.start()
    thread.join(timeout_s)
    return result[0] if result else []


def _describe(element: Any, climb: bool = True) -> ElementInfo | None:
    if element is None:
        return None
    kind = CONTROL_KINDS.get(int(element.control_type), "other")
    if element.is_password:  # check the flag first: the name of a password box is never read
        return ElementInfo("", PASSWORD_KIND, is_password=True)
    if int(element.control_type) in TITLE_NAMED_TYPES:
        return ElementInfo("", kind)
    name = str(element.name or "").strip() or str(getattr(element, "label", "") or "").strip()
    if not name and climb and kind in BORROW_NAME_KINDS:
        return _named_ancestor(element) or ElementInfo("", kind)
    checked: bool | None = None
    if kind == "check box":
        state = element.toggle
        checked = None if state is None else int(state) == 1
    container_name = container_kind = ""
    if kind in CONTAINED_KINDS:
        container_name, container_kind = _container(element)
    return ElementInfo(name, kind, container_name, container_kind, False, checked)


def _named_ancestor(element: Any) -> ElementInfo | None:
    """A click often lands on the icon or text inside a button: use the named control around it."""
    parent = element
    for _ in range(MAX_PARENTS):
        parent = parent.parent_element
        if parent is None:
            return None
        info = _describe(parent, climb=False)
        if info is not None and info.name and info.kind in CLICKABLE_KINDS:
            return info
    return None


def _container(element: Any) -> tuple[str, str]:
    """The name and kind of the nearest drop-down / menu / tab strip within three parents."""
    parent = element
    for _ in range(MAX_PARENTS):
        parent = parent.parent_element
        if parent is None:
            break
        kind = CONTAINER_KINDS.get(int(parent.control_type))
        if kind:
            return str(parent.name or ""), kind
    return "", ""


UIA_TOGGLE_PATTERN_ID = 10015
CLSID_CUIAUTOMATION = "{ff48dba4-60ef-4201-aa87-54103eef594e}"


class _ComInit:  # pragma: no cover - needs a real Windows desktop
    def __init__(self) -> None:
        import ctypes

        self._ole32 = ctypes.windll.ole32  # type: ignore[attr-defined]
        self._ole32.CoInitializeEx(None, 0x0)  # COINIT_MULTITHREADED

    def close(self) -> None:
        self._ole32.CoUninitialize()


class _ComElement:  # pragma: no cover - needs a real Windows desktop
    """One UIA element, read lazily so a password box's name is never fetched."""

    def __init__(self, raw: Any, uia: _ComUia) -> None:
        self._raw = raw
        self._uia = uia

    @property
    def control_type(self) -> int:
        return int(self._raw.CurrentControlType)

    @property
    def is_password(self) -> bool:
        return bool(self._raw.CurrentIsPassword)

    @property
    def name(self) -> str:
        return str(self._raw.CurrentName or "")

    @property
    def label(self) -> str:
        """The name of the element's label (UIA "LabeledBy"), for controls without a name of their own."""
        try:
            return str(self._raw.CurrentLabeledBy.CurrentName or "")
        except Exception:
            return ""

    @property
    def toggle(self) -> int | None:
        try:
            pattern = self._raw.GetCurrentPattern(UIA_TOGGLE_PATTERN_ID)
            return int(pattern.QueryInterface(self._uia.module.IUIAutomationTogglePattern).CurrentToggleState)
        except Exception:
            return None

    @property
    def parent_element(self) -> _ComElement | None:
        try:
            parent = self._uia.walker.GetParentElement(self._raw)
        except Exception:
            return None
        return _ComElement(parent, self._uia) if parent else None


class _ComUia:  # pragma: no cover - needs a real Windows desktop
    """The real UI Automation layer. Created inside the lookup thread, after COM is started."""

    def __init__(self) -> None:
        # comtypes starts COM on the importing thread when it is first imported, in the apartment mode
        # named by `sys.coinit_flags` (default: single-threaded). `_ComInit` already chose
        # multi-threaded, so ask comtypes for the same, or the import fails with RPC_E_CHANGED_MODE
        # ("Cannot change thread mode after it is set"). Must be set before comtypes is imported.
        sys.coinit_flags = 0x0  # type: ignore[attr-defined]  # COINIT_MULTITHREADED
        from comtypes.client import CreateObject, GetModule

        GetModule("UIAutomationCore.dll")
        from comtypes.gen import UIAutomationClient as module

        self.module = module
        self._auto = CreateObject(CLSID_CUIAUTOMATION, interface=module.IUIAutomation)
        self.walker = self._auto.ControlViewWalker

    def element_from_point(self, x: int, y: int) -> _ComElement | None:
        from ctypes import wintypes

        raw = self._auto.ElementFromPoint(wintypes.POINT(int(x), int(y)))
        return _ComElement(raw, self) if raw else None

    def focused_element(self) -> _ComElement | None:
        raw = self._auto.GetFocusedElement()
        return _ComElement(raw, self) if raw else None
