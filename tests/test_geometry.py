"""Region-crop math, including high-DPI and mixed-scaling monitors."""

import pytest

from snapdoc.geometry import (
    MonitorInfo,
    Rect,
    ScreenInfo,
    logical_to_physical,
    match_monitors,
    screen_to_image,
)


def test_from_points_any_drag_direction():
    assert Rect.from_points(50, 40, 10, 20) == Rect(10, 20, 40, 20)


def test_scale_100_percent_is_identity():
    assert logical_to_physical(Rect(10, 20, 300, 200), (1920, 1080), (1920, 1080)) == Rect(10, 20, 300, 200)


@pytest.mark.parametrize("scale", [1.25, 1.5, 1.75, 2.0])
def test_high_dpi_scales_selection(scale):
    logical = (round(2560 / scale), round(1440 / scale))
    r = logical_to_physical(Rect(100, 100, 400, 200), logical, (2560, 1440))
    assert r.x == pytest.approx(100 * scale, abs=2)
    assert r.w == pytest.approx(400 * scale, abs=2)


def test_uses_real_image_size_not_reported_scale():
    # 150% on a 2560-wide panel: Qt says 1707 logical px (rounded). Full width must map to full image.
    r = logical_to_physical(Rect(0, 0, 1707, 960), (1707, 960), (2560, 1440))
    assert (r.x, r.y, r.w, r.h) == (0, 0, 2560, 1440)


def test_clamped_to_image():
    r = logical_to_physical(Rect(-10, -10, 5000, 5000), (100, 100), (200, 200))
    assert r == Rect(0, 0, 200, 200)


def test_as_box_for_pil_crop():
    assert Rect(1, 2, 3, 4).as_box() == (1, 2, 4, 6)


def test_match_monitors_mixed_scaling_windows_style():
    # Laptop 2560x1440 at 150% (primary) + external 1920x1080 at 100% to its right.
    # Windows/Qt: logical origin = physical origin; logical size = physical / scale.
    screens = [ScreenInfo(0, 0, 1707, 960, 1.5), ScreenInfo(2560, 0, 1920, 1080, 1.0)]
    monitors = [MonitorInfo(1, 2560, 0, 1920, 1080), MonitorInfo(2, 0, 0, 2560, 1440)]
    assert match_monitors(screens, monitors) == [2, 1]


def test_match_monitors_macos_style():
    # macOS: mss reports positions/sizes in points (logical), like Qt.
    screens = [ScreenInfo(0, 0, 1512, 982, 2.0), ScreenInfo(-1920, 0, 1920, 1080, 1.0)]
    monitors = [MonitorInfo(1, 0, 0, 1512, 982), MonitorInfo(2, -1920, 0, 1920, 1080)]
    assert match_monitors(screens, monitors) == [1, 2]


def test_match_monitors_more_screens_than_monitors():
    screens = [ScreenInfo(0, 0, 800, 600, 1.0), ScreenInfo(800, 0, 800, 600, 1.0)]
    assert match_monitors(screens, [MonitorInfo(1, 0, 0, 800, 600)]) == [1, None]


def test_screen_to_image_main_monitor_same_scale():
    assert screen_to_image((100, 50), Rect(0, 0, 1920, 1080), (1920, 1080)) == (100, 50)


def test_screen_to_image_second_monitor_left_of_main():
    # Second monitor sits left of the main one, so its desktop x starts at -1920.
    left = Rect(-1920, 0, 1920, 1080)
    assert screen_to_image((-1920, 0), left, (1920, 1080)) == (0, 0)
    assert screen_to_image((-10, 500), left, (1920, 1080)) == (1910, 500)


def test_screen_to_image_scales_for_high_dpi():
    # Click reported in logical pixels on a 150% monitor; screenshot is physical.
    assert screen_to_image((-1000, 300), Rect(-1707, 0, 1707, 960), (2560, 1440)) == (1060, 450)


def test_screen_to_image_click_on_other_monitor_is_none():
    assert screen_to_image((5, 5), Rect(-1920, 0, 1920, 1080), (1920, 1080)) is None
    assert screen_to_image((1920, 5), Rect(0, 0, 1920, 1080), (1920, 1080)) is None
