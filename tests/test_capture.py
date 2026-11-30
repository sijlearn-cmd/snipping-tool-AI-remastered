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
