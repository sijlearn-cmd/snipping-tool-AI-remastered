"""Smooth (anti-aliased) marks: supersampling in draw_all (card 40)."""

import dataclasses

import pytest
from PIL import Image, ImageDraw

from snapdoc.imaging import ANNOTATIONS, Arrow, Box, Ellipse, Highlight, Line
from snapdoc.imaging.annotations import Badge, ClickMarker, Marker, draw_all, hex_to_rgba
from snapdoc.imaging.smooth import GEOMETRY_FIELDS, MAX_LAYER_PIXELS, SUPERSAMPLE, scaled, supersample_factor

RED, WHITE = (255, 0, 0), (255, 255, 255)
# Fields that are numbers but not sizes/positions: they must never be multiplied.
NOT_GEOMETRY = {"number", "opacity"}


def _render(mark, size=(120, 120)):
    return draw_all(Image.new("RGB", size, "white"), [mark])


def _shades(img):
    return {p for p in img.get_flattened_data() if p not in (RED, WHITE)}


def test_diagonal_line_has_in_between_shades():
    img = _render(Line(10, 10, 100, 70, color="#FF0000", width=4))
    assert _shades(img)  # not only pure red and pure white


def test_no_dark_fringe_and_centre_stays_full_colour():
    img = _render(Line(10, 10, 100, 70, color="#FF0000", width=4))
    for r, g, b in img.get_flattened_data():
        assert r == 255  # red channel never drops: no dark fringe
        assert g == b  # a mix of red and white only
    mid = (55, 40)  # on the line (slope 60/90)
    assert img.getpixel(mid) == RED


@pytest.mark.parametrize(
    "mark",
    [
        Arrow(10, 100, 100, 20, color="#FF0000"),
        Ellipse(10, 10, 90, 70, color="#FF0000"),
        ClickMarker(60, 60, radius=30, color="#FF0000"),
        Badge(60, 60, 7, color="#FF0000", size=60),
    ],
)
def test_curved_and_angled_marks_are_smooth(mark):
    assert _shades(_render(mark))


def _plain(img, mark):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    mark.draw(ImageDraw.Draw(layer))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


@pytest.mark.parametrize("mark", [Box(20, 30, 50, 40, color="#FF0000", width=3), Highlight(15, 25, 60, 30)])
def test_box_and_highlight_stay_pixel_identical(mark):
    src = Image.new("RGB", (120, 120), "white")
    assert draw_all(src, [mark]).tobytes() == _plain(src, mark).tobytes()


def test_mark_keeps_its_place_and_thickness():
    mark = Line(10, 60, 110, 60, color="#FF0000", width=6)  # horizontal: thickness is easy to count
    new, old = _render(mark), _plain(Image.new("RGB", (120, 120), "white"), mark)

    def column(img, x):
        return [y for y in range(120) if img.getpixel((x, y)) != WHITE]

    n, o = column(new, 60), column(old, 60)
    assert abs(len(n) - len(o)) <= 1 and abs(min(n) - min(o)) <= 1 and abs(max(n) - max(o)) <= 1
    assert abs(sum(_ink(new)) - sum(_ink(old))) / sum(_ink(old)) < 0.05  # same amount of ink


def _ink(img):
    return [255 - g for _, g, _ in img.get_flattened_data()]


def test_supersample_factor_respects_budget():
    assert supersample_factor((1920, 1080)) == SUPERSAMPLE == 4
    assert supersample_factor((3840, 2160)) >= 2
    assert 1 <= supersample_factor((8000, 4000)) < 4
    assert supersample_factor((8000, 4000)) in (1, 2, 3)
    assert supersample_factor((100, 100), budget=50) == 1
    k = supersample_factor((8000, 4000))
    assert 8000 * 4000 * k * k <= MAX_LAYER_PIXELS or k == 1


def test_every_numeric_field_is_classified():
    for kind in ANNOTATIONS.kinds():
        cls = ANNOTATIONS._kinds[kind]
        for f in dataclasses.fields(cls):
            if f.type in ("int", "float", int, float):
                assert f.name in GEOMETRY_FIELDS or f.name in NOT_GEOMETRY, (
                    f"{kind}.{f.name}: add it to smooth.GEOMETRY_FIELDS (a size/position) or to NOT_GEOMETRY here"
                )


def test_scaled_multiplies_geometry_only():
    b = Badge(10, 20, 3, color="#112233", size=28)
    s = scaled(b, 4)
    assert (s.x, s.y, s.size) == (40, 80, 112)
    assert (s.number, s.color) == (3, "#112233")
    h = scaled(Highlight(1, 2, 3, 4, opacity=0.4), 2)
    assert (h.x, h.y, h.w, h.h, h.opacity) == (2, 4, 7, 9, 0.4)  # w, h: the edge pixel counts, (w+1)*k-1
    assert b.x == 10  # the original is untouched
    assert hex_to_rgba("#FF0000")  # (keeps the import honest)


def test_marker_points_scaled():
    s = scaled(Marker(points=[(1, 2), (3, 4)], width=10, opacity=0.5), 4)
    assert s.points == [(4, 8), (12, 16)] and s.width == 40 and s.opacity == 0.5
