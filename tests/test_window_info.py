"""Focus helpers in window_info: remember the front window and give focus back (Win32 faked)."""

from snapdoc import window_info


class FakeUser32:
    def __init__(self, foreground=42, raises=False):
        self.foreground = foreground
        self.raises = raises
        self.set_calls = []

    def GetForegroundWindow(self):
        return self.foreground

    def SetForegroundWindow(self, handle):
        if self.raises:
            raise OSError("denied")
        self.set_calls.append(handle)
        return 1


def test_foreground_none_off_windows():
    assert window_info.foreground_handle(platform="linux") is None
    assert window_info.activate(42, platform="linux") is False


def test_foreground_and_activate_with_fake_user32():
    fake = FakeUser32(foreground=42)
    assert window_info.foreground_handle(platform="win32", user32=fake) == 42
    assert window_info.activate(42, platform="win32", user32=fake) is True
    assert fake.set_calls == [42]


def test_no_foreground_window_is_none():
    assert window_info.foreground_handle(platform="win32", user32=FakeUser32(foreground=0)) is None


def test_activate_errors_return_false():
    assert window_info.activate(42, platform="win32", user32=FakeUser32(raises=True)) is False
