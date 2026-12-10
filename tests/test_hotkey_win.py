"""Tests for snapdoc.hotkey_win using a fake user32 (no Windows needed)."""

from __future__ import annotations

import queue
import threading

from snapdoc import hotkey_win
from snapdoc.hotkey_win import (
    MOD_NOREPEAT,
    MOD_SHIFT,
    VK_F10,
    SystemHotkeys,
    to_win,
)
from snapdoc.hotkeys import PRESETS, Hotkey, parse


class FakeUser32:
    """Records calls; ``taken`` maps (modifiers, vk) to the error it fails with."""

    def __init__(self, taken: dict[tuple[int, int], int] | None = None) -> None:
        self.taken = taken or {}
        self.registered: dict[int, tuple[int, int]] = {}
        self.unregistered: list[int] = []
        self.calls: list[str] = []
        self.threads: set[int] = set()
        self._queue: queue.Queue[tuple[int, int] | None] = queue.Queue()

    def thread_id(self) -> int:
        self.calls.append("thread_id")
        return threading.get_ident()

    def register_hotkey(self, hotkey_id: int, modifiers: int, vk: int) -> int:
        self.calls.append("register")
        self.threads.add(threading.get_ident())
        if (modifiers, vk) in self.taken:
            return self.taken[(modifiers, vk)]
        self.registered[hotkey_id] = (modifiers, vk)
        return 0

    def unregister_hotkey(self, hotkey_id: int) -> None:
        self.calls.append("unregister")
        self.threads.add(threading.get_ident())
        self.unregistered.append(hotkey_id)

    def get_message(self) -> tuple[int, int] | None:
        return self._queue.get(timeout=5)

    def post_quit(self, thread_id: int) -> None:
        self._queue.put(None)

    def press(self, hotkey_id: int) -> None:
        self._queue.put((hotkey_win.WM_HOTKEY, hotkey_id))


def _fkeys() -> dict[str, Hotkey]:
    return {a: hk for a, text in PRESETS["fkeys"].items() if (hk := parse(text))}


def test_to_win_codes() -> None:
    f10 = parse("F10")
    shift_f10 = parse("Shift+F10")
    assert f10 and shift_f10
    assert to_win(f10) == (MOD_NOREPEAT, VK_F10)
    assert to_win(shift_f10) == (MOD_SHIFT | MOD_NOREPEAT, VK_F10)
    assert VK_F10 == 0x79
    ctrl_alt_a = parse("Ctrl+Alt+A")
    assert ctrl_alt_a and to_win(ctrl_alt_a) == (2 | 1 | MOD_NOREPEAT, ord("A"))
    assert to_win(Hotkey((), "Print"))[1] == 0x2C


def test_register_all() -> None:
    fake = FakeUser32()
    keys = SystemHotkeys(user32=fake, platform="win32")
    try:
        assert keys.register(_fkeys(), lambda action: None) == {}
        assert len(fake.registered) == 5
    finally:
        keys.unregister_all()


def test_taken_key_reported() -> None:
    fake = FakeUser32(taken={(MOD_NOREPEAT, 0x2C): 1409})
    keys = SystemHotkeys(user32=fake, platform="win32")
    try:
        result = keys.register(
            {a: parse(t) for a, t in PRESETS["printscreen"].items() if parse(t)},  # type: ignore[misc]
            lambda action: None,
        )
        assert result == {"full": "Print Screen is used by another app"}
        assert len(fake.registered) == 4
    finally:
        keys.unregister_all()


def test_wm_hotkey_calls_back() -> None:
    fake = FakeUser32()
    pressed: list[str] = []
    got = threading.Event()

    def on_press(action: str) -> None:
        pressed.append(action)
        got.set()

    keys = SystemHotkeys(user32=fake, platform="win32")
    try:
        keys.register(_fkeys(), on_press)
        region_id = next(i for i, (_, vk) in fake.registered.items() if vk == VK_F10 and not (_ & MOD_SHIFT))
        fake.press(region_id)
        assert got.wait(5)
    finally:
        keys.unregister_all()
    assert pressed == ["region"]


def test_unregister_stops_thread() -> None:
    fake = FakeUser32()
    keys = SystemHotkeys(user32=fake, platform="win32")
    keys.register(_fkeys(), lambda action: None)
    thread = keys._thread
    assert thread is not None and thread.is_alive()
    keys.unregister_all()
    thread.join(5)
    assert not thread.is_alive()
    assert sorted(fake.unregistered) == sorted(fake.registered)
    # registered and unregistered on the same thread (Windows requires it)
    assert len(fake.threads) == 1
    keys.unregister_all()  # safe twice


def test_not_supported_elsewhere() -> None:
    for platform in ("linux", "darwin"):
        assert hotkey_win.supported(platform) is False
        fake = FakeUser32()
        result = SystemHotkeys(user32=fake, platform=platform).register(_fkeys(), lambda a: None)
        assert result == dict.fromkeys(_fkeys(), "not supported here")
        assert fake.calls == []
    assert hotkey_win.supported("win32") is True
