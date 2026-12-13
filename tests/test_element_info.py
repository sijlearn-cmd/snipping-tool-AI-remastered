"""element_info: read the clicked / focused control. The Windows UI Automation layer is faked."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest

from snapdoc import element_info
from snapdoc.ui_element import ElementInfo

PROBE = Path(__file__).resolve().parent.parent / "scripts" / "uia_probe.py"


class FakeElement:
    """Stands in for one UIA element. `reads` records which properties were read."""

    def __init__(self, name="", control_type=50000, parent=None, is_password=False, toggle=None):
        self._name = name
        self.control_type = control_type
        self.parent_element = parent
        self.is_password = is_password
        self.toggle = toggle
        self.reads = []

    @property
    def name(self):
        self.reads.append("name")
        return self._name


class FakeUia:
    """Stands in for the UIA backend: the element lookups plus the toggle state and the parent walk."""

    def __init__(self, element=None, delay=0.0, error=None):
        self.element = element
        self.delay = delay
        self.error = error

    def _answer(self):
        if self.delay:
            time.sleep(self.delay)
        if self.error:
            raise self.error
        return self.element

    def element_from_point(self, x, y):
        return self._answer()

    def focused_element(self):
        return self._answer()


def test_none_off_windows(monkeypatch):
    monkeypatch.delitem(sys.modules, "comtypes", raising=False)
    assert element_info.element_at(10, 20, platform="linux") is None
    assert element_info.focused_element(platform="darwin") is None
    assert "comtypes" not in sys.modules


def test_button_from_fake_uia():
    uia = FakeUia(FakeElement("Add to Cart", control_type=50000))
    assert element_info.element_at(5, 6, platform="win32", uia=uia) == ElementInfo("Add to Cart", "button")
    assert element_info.focused_element(platform="win32", uia=uia) == ElementInfo("Add to Cart", "button")


def test_list_item_container():
    combo = FakeElement("Size", control_type=50003)
    popup = FakeElement("", control_type=50008, parent=combo)  # the list between the item and the combo box
    item = FakeElement("Large", control_type=50007, parent=popup)
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(item))
    assert info == ElementInfo("Large", "list item", container_name="Size", container_kind="drop-down")


def test_container_search_stops_after_three_parents():
    far = FakeElement("Size", control_type=50003)
    a = FakeElement("", 50026, parent=far)
    b = FakeElement("", 50026, parent=a)
    c = FakeElement("", 50026, parent=b)
    item = FakeElement("Large", control_type=50007, parent=c)
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(item))
    assert info is not None and info.container_name == ""


def test_check_box_state():
    box = FakeElement("Remember me", control_type=50002, toggle=1)
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(box))
    assert info == ElementInfo("Remember me", "check box", checked=True)


def test_password_flag():
    box = FakeElement("Secret123", control_type=50004, is_password=True)
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(box))
    assert info is not None and info.is_password is True
    assert info.name == "" and info.kind == "text box"
    assert "name" not in box.reads


def test_timeout_returns_none():
    uia = FakeUia(FakeElement("Slow", 50000), delay=1.0)
    start = time.monotonic()
    assert element_info.element_at(1, 1, timeout_s=0.2, platform="win32", uia=uia) is None
    assert time.monotonic() - start < 0.5


def test_uia_error_returns_none():
    uia = FakeUia(error=OSError("UIA_E_ELEMENTNOTAVAILABLE"))
    assert element_info.element_at(1, 1, platform="win32", uia=uia) is None
    assert element_info.focused_element(platform="win32", uia=uia) is None


def test_no_element_is_none():
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(None)) is None


def test_unknown_control_type_is_other():
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(FakeElement("Thing", 59999)))
    assert info == ElementInfo("Thing", "other")


def test_blank_name_uses_label():
    box = FakeElement("", control_type=50003)
    box.label = "Size"
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(box)) == ElementInfo(
        "Size", "drop-down"
    )


def test_nameless_inner_element_uses_named_button_around_it():
    button = FakeElement("Shop", control_type=50000)
    inner = FakeElement("", control_type=50020, parent=FakeElement("", 50026, parent=button))
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(inner)) == ElementInfo(
        "Shop", "button"
    )


def test_nameless_inner_element_without_named_control_stays_blank():
    inner = FakeElement("", control_type=50020, parent=FakeElement("Page", 50030))
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(inner)) == ElementInfo("", "other")


def test_page_title_is_not_used_as_a_name():
    page = FakeElement("HTML Controls page title", control_type=50030)
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(page)) == ElementInfo("", "other")


def test_group_name_is_not_used_when_clicking_empty_space():
    group = FakeElement("Shop", control_type=50026)
    assert element_info.element_at(1, 1, platform="win32", uia=FakeUia(group)) == ElementInfo("", "other")


def test_nameless_check_box_uses_named_check_box_around_it():
    outer = FakeElement("Install - Washer", control_type=50002, toggle=0)
    inner = FakeElement("", control_type=50002, parent=outer)
    info = element_info.element_at(1, 1, platform="win32", uia=FakeUia(inner))
    assert info == ElementInfo("Install - Washer", "check box", checked=False)


def test_blank_first_answer_is_asked_again():
    class Warming(FakeUia):
        def __init__(self):
            super().__init__()
            self.calls = 0

        def element_from_point(self, x, y):
            self.calls += 1
            return FakeElement("" if self.calls == 1 else "Mercedes", control_type=50020)

    uia = Warming()
    assert element_info.element_at(1, 1, platform="win32", uia=uia) == ElementInfo("Mercedes", "other")
    assert uia.calls == 2


def test_control_chain_lists_type_ids_and_names():
    top = FakeElement("Cars", control_type=50030)
    item = FakeElement("Mercedes", control_type=50020, parent=top)
    assert element_info.control_chain(1, 1, platform="win32", uia=FakeUia(item)) == [
        (50020, "Mercedes"),
        (50030, "Cars"),
    ]
    assert element_info.control_chain(1, 1, platform="linux") == []


def _load_probe():
    import importlib.util

    spec = importlib.util.spec_from_file_location("uia_probe", PROBE)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_probe_stops_after_the_requested_clicks():
    import queue

    probe = _load_probe()
    q = queue.Queue()
    for n in range(30):
        q.put((n, n))
    lines = []
    shown = probe.read_clicks(q, 10, lambda x, y: f"el{x}", str, lambda: False, out=lines.append, settle_s=0)
    assert shown == 10
    assert len(lines) == 20
    assert q.qsize() == 20  # the rest are left alone


def test_probe_skips_clicks_in_its_own_window():
    import queue

    probe = _load_probe()
    q = queue.Queue()
    for n in range(4):
        q.put((n, n))
    own = iter([True, False, True, False])
    lines = []
    shown = probe.read_clicks(
        q, 2, lambda x, y: f"el{x}", str, lambda: next(own), out=lines.append, settle_s=0
    )
    assert shown == 2
    assert lines[0].startswith("1. (1, 1)") and lines[2].startswith("2. (3, 3)")


def test_probe_help():
    result = subprocess.run(
        [sys.executable, str(PROBE), "--help"], capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0
    assert "typed" in result.stdout.lower()
    assert "click" in result.stdout.lower()


@pytest.mark.parametrize("control_type", sorted(element_info.CONTROL_KINDS))
def test_every_mapped_kind_is_known(control_type):
    from snapdoc.ui_element import KINDS

    assert element_info.CONTROL_KINDS[control_type] in KINDS


def test_probe_prints_the_debug_chain_after_its_own_click():
    import queue

    probe = _load_probe()
    q = queue.Queue()
    q.put((1, 1))
    q.put((2, 2))
    lines = []
    probe.read_clicks(
        q,
        2,
        lambda x, y: f"el{x}",
        str,
        lambda: False,
        lambda x, y: f"chain{x}",
        out=lines.append,
        settle_s=0,
    )
    assert lines == [
        "1. (1, 1) el1",
        "   caption: el1",
        "chain1",
        "2. (2, 2) el2",
        "   caption: el2",
        "chain2",
    ]
