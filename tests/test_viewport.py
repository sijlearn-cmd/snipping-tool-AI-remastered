"""Zoom/pan maths for the preview (snapdoc.viewport, no Qt)."""

from __future__ import annotations

import pytest

from snapdoc.viewport import MARGIN, MAX_ZOOM, MIN_ZOOM, Viewport


def test_fit_wide_image_fills_width_and_is_centred():
    vp = Viewport(2000, 500, 1000, 800)
    assert vp.zoom == pytest.approx((1000 - 2 * MARGIN) / 2000)
    x, y, w, h = vp.image_rect()
    assert x == pytest.approx(MARGIN) and y == pytest.approx((800 - h) / 2)


def test_fit_tall_image_fills_height():
    vp = Viewport(500, 2000, 1000, 800)
    assert vp.zoom == pytest.approx((800 - 2 * MARGIN) / 2000)
    x, _, w, _ = vp.image_rect()
    assert x == pytest.approx((1000 - w) / 2)


def test_zoom_at_keeps_anchor_still():
    vp = Viewport(1000, 1000, 400, 400)
    vp.zoom_at(1 / vp.zoom, (200, 200))  # 100 %: image bigger than view in both axes
    anchor = (130.0, 270.0)
    before = vp.view_to_image(*anchor)
    vp.zoom_at(2.0, anchor)
    assert vp.zoom == pytest.approx(2.0)
    assert vp.view_to_image(*anchor) == pytest.approx(before)
    assert not vp.fitted


def test_zoom_is_clamped():
    vp = Viewport(100, 100, 400, 400)
    vp.zoom_at(1000, (0, 0))
    assert vp.zoom == MAX_ZOOM
    vp.zoom_at(1e-6, (0, 0))
    assert vp.zoom == MIN_ZOOM


def test_cannot_pan_image_out_of_view():
    vp = Viewport(1000, 1000, 400, 400)
    vp.actual()
    vp.pan(10_000, 10_000)
    assert vp.offset == (0, 0)  # left/top edge stops at the view edge
    vp.pan(-10_000, -10_000)
    assert vp.offset == (400 - 1000, 400 - 1000)


def test_small_image_stays_centred_when_panned():
    vp = Viewport(100, 100, 400, 400)
    vp.actual()
    vp.pan(50, 50)
    assert vp.offset == (150, 150)


def test_view_image_round_trip():
    vp = Viewport(1600, 900, 800, 600)
    vp.zoom_at(3.0, (321, 123))
    for pt in [(0, 0), (12.5, 400), (799, 599)]:
        assert vp.image_to_view(*vp.view_to_image(*pt)) == pytest.approx(pt)


def test_resize_refits_only_in_fit_mode():
    vp = Viewport(1000, 1000, 400, 400)
    vp.resize(800, 800)
    assert vp.zoom == pytest.approx(vp.fit_zoom())
    vp.actual()
    vp.resize(600, 600)
    assert vp.zoom == pytest.approx(1.0)


@pytest.mark.parametrize("size", [(1000, 1000, 400, 400), (1918, 1037, 777, 531)])
def test_actual_is_exactly_100_percent(size):
    vp = Viewport(*size)
    vp.actual()
    assert vp.zoom == 1.0  # exact, not approx: the label and pixel-perfect view rely on it


def test_fit_does_not_upscale_small_image():
    vp = Viewport(956, 488, 1400, 700)
    assert vp.fit_zoom() == 1.0
    assert vp.zoom == 1.0
    assert vp.fitted  # still in Fit mode, so a resize re-fits


def test_fit_shrinks_big_image():
    vp = Viewport(1920, 1080, 1400, 700)
    assert vp.zoom < 1.0
    x, y, w, h = vp.image_rect()
    assert x >= 0 and y >= 0 and x + w <= 1400 and y + h <= 700


def test_zoom_in_past_100_after_fit():
    vp = Viewport(956, 488, 1400, 700)
    vp.zoom_at(1.25, (700, 350))
    assert vp.zoom == pytest.approx(1.25)
    assert not vp.fitted


def test_fit_tiny_image():
    vp = Viewport(1, 1, 1400, 700)
    assert vp.zoom == 1.0
    vp = Viewport(0, 0, 0, 0)  # degenerate sizes must not divide by zero
    assert vp.zoom == 1.0
