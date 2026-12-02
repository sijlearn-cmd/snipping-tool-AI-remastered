"""env_info: OS / screens / version text, with no host name or user name."""

import platform

from snapdoc import capture, env_info
from snapdoc.geometry import MonitorInfo


def test_os_description_uses_system_and_release(monkeypatch):
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(platform, "release", lambda: "11")
    assert env_info.os_description() == "Windows 11"


def test_never_reads_host_name(monkeypatch):
    def boom():
        raise AssertionError("host name must not be read")

    monkeypatch.setattr(platform, "node", boom)
    env_info.env_rows()


def test_screens_listed(monkeypatch):
    mons = [MonitorInfo(1, 0, 0, 1920, 1080), MonitorInfo(2, 1920, 0, 2560, 1440)]
    monkeypatch.setattr(capture, "list_monitors", lambda: mons)
    assert env_info.screen_description() == "2 screens: 1920x1080, 2560x1440"


def test_one_screen_is_singular(monkeypatch):
    monkeypatch.setattr(capture, "list_monitors", lambda: [MonitorInfo(1, 0, 0, 800, 600)])
    assert env_info.screen_description() == "1 screen: 800x600"


def test_failed_monitor_query_leaves_row_out(monkeypatch):
    def fail():
        raise RuntimeError("no display")

    monkeypatch.setattr(capture, "list_monitors", fail)
    assert env_info.screen_description() is None
    assert "Screens" not in dict(env_info.env_rows())


def test_rows_include_version():
    assert env_info.__version__ in dict(env_info.env_rows())["SnapDoc"]
