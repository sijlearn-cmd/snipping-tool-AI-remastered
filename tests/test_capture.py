"""Platform checks: clear errors for macOS permission and Linux Wayland."""

import pytest

from snapdoc import capture
from snapdoc.capture import CaptureError, check_supported


def test_wayland_is_rejected_with_help():
    with pytest.raises(CaptureError, match="Wayland"):
        check_supported("linux", {"XDG_SESSION_TYPE": "wayland", "DISPLAY": ":0"})


def test_wayland_display_variable_is_detected():
    with pytest.raises(CaptureError, match="Xorg"):
        check_supported("linux", {"WAYLAND_DISPLAY": "wayland-0", "DISPLAY": ":0"})


def test_x11_ok():
    check_supported("linux", {"XDG_SESSION_TYPE": "x11", "DISPLAY": ":0"})


def test_linux_without_display():
    with pytest.raises(CaptureError, match="DISPLAY"):
        check_supported("linux", {})


def test_mac_without_permission():
    with pytest.raises(CaptureError, match="Screen Recording"):
        check_supported("darwin", {}, mac_permission=lambda: False)


@pytest.mark.parametrize("answer", [True, None])  # None = couldn't check -> don't block
def test_mac_with_permission_or_unknown(answer):
    check_supported("darwin", {}, mac_permission=lambda: answer)


def test_windows_always_ok():
    check_supported("win32", {})


def test_grab_wraps_low_level_errors(monkeypatch):
    class Broken:
        def __enter__(self):
            raise RuntimeError("XGetImage failed")

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(capture, "check_supported", lambda: None)
    monkeypatch.setattr(capture, "_open_mss", lambda: Broken())
    with pytest.raises(CaptureError, match="XGetImage failed"):
        capture.grab(1)


# ---------- active-window capture (card 12) ----------
from snapdoc import window_info  # noqa: E402
from snapdoc.geometry import Rect  # noqa: E402


class _FakeShot:
    def __init__(self, w, h):
        self.size = (w, h)
        self.bgra = b"\x00" * (w * h * 4)


class _FakeMss:
    """Two 100x100 screens side by side: the virtual desktop is (0, 0, 200, 100)."""

    monitors = [{"left": 0, "top": 0, "width": 200, "height": 100}]

    def __init__(self):
        self.grabbed = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def grab(self, mon):
        self.grabbed = mon
        return _FakeShot(mon["width"], mon["height"])


@pytest.fixture
def fake_mss(monkeypatch):
    fake = _FakeMss()
    monkeypatch.setattr(capture, "check_supported", lambda: None)
    monkeypatch.setattr(capture, "_open_mss", lambda: fake)
    return fake


def test_grab_rect_inside_screen(fake_mss):
    img = capture.grab_rect(Rect(10, 20, 30, 40))
    assert img.size == (30, 40)
    assert fake_mss.grabbed == {"left": 10, "top": 20, "width": 30, "height": 40}


def test_grab_rect_is_clamped_to_virtual_screen(fake_mss):
    # A maximized window pokes a few pixels past every edge.
    img = capture.grab_rect(Rect(-8, -8, 216, 116))
    assert img.size == (200, 100)
    assert fake_mss.grabbed == {"left": 0, "top": 0, "width": 200, "height": 100}


def test_grab_rect_off_screen_is_a_clear_error(fake_mss):
    with pytest.raises(CaptureError, match="off screen"):
        capture.grab_rect(Rect(500, 500, 50, 50))


def test_clamp_rect_no_overlap():
    assert capture.clamp_rect(Rect(0, 0, 10, 10), Rect(10, 0, 10, 10)) is None


@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_window_info_falls_back_elsewhere(monkeypatch, platform):
    monkeypatch.setattr(window_info.sys, "platform", platform)
    assert window_info.active_window() is None


def test_window_info_never_crashes_on_windows(monkeypatch):
    def boom():
        raise OSError("no foreground window")

    monkeypatch.setattr(window_info, "_windows_active_window", boom)
    assert window_info.active_window("win32") is None


def test_rect_text_round_trip():
    assert capture.rect_from_text(capture.rect_to_text(Rect(-20, 5, 300, 200))) == Rect(-20, 5, 300, 200)


@pytest.mark.parametrize("bad", ["", "1,2,3", "a,b,c,d", "0,0,0,5", "0,0,5,-1", None])
def test_rect_from_text_rejects_bad_values(bad):
    assert capture.rect_from_text(bad) is None


def test_clamp_rect_trims_to_smaller_screen_layout():
    # The monitor that held the region was unplugged: only 1000x800 remains.
    assert capture.clamp_rect(Rect(900, 700, 400, 300), Rect(0, 0, 1000, 800)) == Rect(900, 700, 100, 100)
