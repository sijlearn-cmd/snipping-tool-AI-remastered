"""Non-destructive editing: annotations and operations, their registry and rendering."""

import pytest
from PIL import Image

from snapdoc.imaging import (
    ANNOTATIONS,
    OPERATIONS,
    Arrow,
    Box,
    Crop,
    Ellipse,
    Highlight,
    Line,
    Resize,
    has_edits,
    render_step,
    rendered_path,
)
from snapdoc.imaging.annotations import Marker, draw_all
from snapdoc.imaging.registry import Unknown
from snapdoc.imaging.stroke import simplify
from snapdoc.model import Step


@pytest.fixture
def step(tmp_path):
    p = tmp_path / "s.png"
    Image.new("RGB", (200, 100), "white").save(p)
    return Step(str(p))


def test_highlight_tints_only_its_area(step):
    step.annotations = [Highlight(10, 10, 50, 20, color="#FFFF00", opacity=0.5)]
    img = render_step(step)
    r, g, b = img.getpixel((20, 20))
    assert (r, g) == (255, 255) and b < 200  # yellow-ish
    assert img.getpixel((150, 80)) == (255, 255, 255)  # untouched elsewhere


def test_box_draws_outline_not_fill(step):
    step.annotations = [Box(20, 20, 100, 50, color="#FF0000", width=3)]
    img = render_step(step)
    assert img.getpixel((20, 40)) == (255, 0, 0)
    assert img.getpixel((70, 45)) == (255, 255, 255)


def test_original_file_is_never_changed(step):
    before = open(step.image_path, "rb").read()
    step.annotations = [Box(0, 0, 10, 10)]
    render_step(step)
    assert open(step.image_path, "rb").read() == before


def test_resize_shrinks_keeping_ratio_and_never_enlarges(step):
    step.operations = [Resize(max_width=100)]
    assert render_step(step).size == (100, 50)
    step.operations = [Resize(max_width=1000)]
    assert render_step(step).size == (200, 100)


def test_annotations_drawn_before_resize(step):
    step.annotations = [Box(0, 0, 199, 99, color="#FF0000", width=4)]
    step.operations = [Resize(max_width=100)]
    img = render_step(step)
    assert img.size == (100, 50)
    assert img.getpixel((0, 25))[0] > 200  # the box edge survived the resize


def test_rendered_path_uses_original_when_unedited(step, tmp_path):
    assert not has_edits(step)
    assert rendered_path(step, tmp_path) == step.image_path
    step.annotations = [Box(0, 0, 5, 5)]
    assert rendered_path(step, tmp_path) != step.image_path


def test_registry_round_trip():
    for obj, reg in ((Highlight(1, 2, 3, 4), ANNOTATIONS), (Resize(max_height=9), OPERATIONS)):
        assert reg.from_dict(obj.to_dict()) == obj


def test_unknown_kind_is_kept_and_ignored(step):
    data = {"kind": "sparkles", "x": 1}
    u = ANNOTATIONS.from_dict(data)
    assert isinstance(u, Unknown) and u.to_dict() == data
    step.annotations = [u]
    assert render_step(step).getpixel((1, 1)) == (255, 255, 255)


def test_duplicate_kind_rejected():
    with pytest.raises(ValueError):
        ANNOTATIONS.register(Box)


@pytest.mark.parametrize(
    "ann",
    [Ellipse(10, 10, 80, 60), Line(5, 5, 150, 80, color="#00FF00", width=2), Arrow(20, 50, 180, 50, width=6)],
)
def test_new_marks_save_and_load(ann):
    data = ann.to_dict()
    assert data["kind"] in ("ellipse", "line", "arrow")
    assert ANNOTATIONS.from_dict(data) == ann


def test_ellipse_draws_outline_and_leaves_centre(step):
    step.annotations = [Ellipse(20, 10, 100, 60, color="#FF0000", width=4)]
    img = render_step(step)
    assert img.getpixel((70, 40)) == (255, 255, 255)  # centre untouched
    assert img.getpixel((22, 40)) == (255, 0, 0)  # left edge of the oval


def test_line_colours_its_path(step):
    step.annotations = [Line(10, 50, 190, 50, color="#0000FF", width=4)]
    img = render_step(step)
    assert img.getpixel((100, 50)) == (0, 0, 255)
    assert img.getpixel((100, 20)) == (255, 255, 255)


@pytest.mark.parametrize("start, end", [((10, 50), (150, 50)), ((150, 50), (10, 50)), ((100, 90), (100, 10))])
def test_arrow_head_points_where_drag_ended(step, start, end):
    arrow = Arrow(*start, *end, color="#FF0000", width=4)
    assert arrow.head()[0] == end
    step.annotations = [arrow]
    img = render_step(step)
    ex, ey = end
    dx, dy = (start[0] > ex) - (start[0] < ex), (start[1] > ey) - (start[1] < ey)  # step back towards start
    assert img.getpixel((ex + 3 * dx, ey + 3 * dy)) == (
        255,
        0,
        0,
    )  # near the tip coloured (the very point is smoothed)
    assert img.getpixel((ex - 3 * dx, ey - 3 * dy)) == (255, 255, 255)  # nothing past the tip
    # the head is wider than the shaft
    hx, hy = ex + 12 * dx, ey + 12 * dy
    assert img.getpixel((hx + 4 * dy, hy + 4 * dx)) == (255, 0, 0)  # shaft is only 2 px each side


def test_click_marker_draws_ring_and_dot():
    from snapdoc.imaging.annotations import ClickMarker, draw_all

    img = Image.new("RGB", (100, 100), "white")
    out = draw_all(img, [ClickMarker(50, 50, radius=20, color="#00FF00")])
    assert out.getpixel((50, 50)) == (0, 255, 0)  # centre dot
    assert out.getpixel((50, 31)) == (0, 255, 0)  # on the ring
    assert out.getpixel((50, 40)) == (255, 255, 255)  # gap between dot and ring
    assert out.getpixel((5, 5)) == (255, 255, 255)  # outside


def test_click_marker_round_trips_like_other_marks():
    from snapdoc.imaging.annotations import ClickMarker

    m = ClickMarker(3, 4)
    assert ANNOTATIONS.from_dict(m.to_dict()) == m


def _noisy(tmp_path):
    import random

    random.seed(1)
    img = Image.new("RGB", (120, 80))
    img.putdata([tuple(random.randrange(256) for _ in range(3)) for _ in range(120 * 80)])
    return img


def _variance(img, box):
    vals = list(img.crop(box).convert("L").tobytes())
    mean = sum(vals) / len(vals)
    return sum((v - mean) ** 2 for v in vals) / len(vals)


@pytest.mark.parametrize("mode", ["pixelate", "blur", "black"])
def test_redact_destroys_detail_but_not_outside(tmp_path, mode):
    from snapdoc.imaging.annotations import Redact, draw_all

    src = _noisy(tmp_path)
    before = src.copy()
    out = draw_all(src, [Redact(20, 20, 60, 40, mode=mode)])
    area = (20, 20, 80, 60)
    assert _variance(out, area) < _variance(before, area) * (0.5 if mode == "pixelate" else 0.1)
    assert out.crop((90, 0, 120, 80)).tobytes() == before.crop((90, 0, 120, 80)).tobytes()
    assert src.tobytes() == before.tobytes()  # the source image object is not modified


def test_redact_clamps_out_of_bounds(tmp_path):
    from snapdoc.imaging.annotations import Redact, draw_all

    src = _noisy(tmp_path)
    out = draw_all(src, [Redact(-30, -30, 60, 60, "black"), Redact(100, 60, 500, 500, "blur")])
    assert out.size == src.size and out.getpixel((0, 0)) == (0, 0, 0)
    assert draw_all(src, [Redact(500, 500, 10, 10)]).tobytes() == src.tobytes()


def test_redact_in_rendered_step_keeps_original_file(step):
    from snapdoc.imaging.annotations import Redact

    step.annotations = [Redact(0, 0, 200, 100, "black")]
    assert render_step(step).getpixel((5, 5)) == (0, 0, 0)
    with Image.open(step.image_path) as im:
        assert im.convert("RGB").getpixel((5, 5)) == (255, 255, 255)


def test_redact_tool_makes_redaction():
    from snapdoc.gui.tools import default_tools

    tool = next(t for t in default_tools() if t.id == "redact")
    tool.press(10, 10)
    ann = tool.release(60, 50)
    assert ann is not None and ann.kind == "redact"


def test_crop_output_size_equals_crop(step):
    step.operations = [Crop(10, 20, 50, 30)]
    assert render_step(step).size == (50, 30)


def test_crop_is_clamped_to_the_image(step):
    step.operations = [Crop(150, 80, 500, 500)]
    assert render_step(step).size == (50, 20)


def test_crop_runs_before_resize_whatever_the_list_order(step):
    step.operations = [Resize(max_width=25), Crop(0, 0, 100, 100)]
    assert render_step(step).size == (25, 25)  # crop to 100x100, then shrink to 25 wide


def test_crop_keeps_marks_and_leaves_original_alone(step):
    before = open(step.image_path, "rb").read()
    step.annotations = [Box(20, 20, 30, 30, color="#FF0000", width=3)]
    step.operations = [Crop(10, 10, 60, 60)]
    img = render_step(step)
    assert img.size == (60, 60)
    assert img.getpixel((10, 25)) == (255, 0, 0)  # box edge at x=20 is now x=10
    assert open(step.image_path, "rb").read() == before


def test_crop_round_trips_through_save_and_load(step, tmp_path):
    from snapdoc.session import step_from_dict, step_to_dict

    step.operations = [Crop(1, 2, 3, 4), Resize(max_width=50)]
    back = step_from_dict(step_to_dict(step), tmp_path)
    assert back.operations == [Crop(1, 2, 3, 4), Resize(max_width=50)]


def test_badge_is_a_filled_circle_with_white_number(tmp_path):
    from snapdoc.imaging.annotations import Badge

    p = tmp_path / "b.png"
    Image.new("RGB", (100, 100), "white").save(p)
    s = Step(str(p), annotations=[Badge(50, 50, 7, color="#FF0000", size=40)])
    img = render_step(s)
    assert img.getpixel((50 - 17, 50 - 3)) == (255, 0, 0)  # inside the circle, away from the digit
    assert img.getpixel((5, 5)) == (255, 255, 255)  # outside stays untouched
    centre = [img.getpixel((x, y)) for x in range(44, 57) for y in range(42, 59)]
    assert (255, 255, 255) in centre  # the white digit


def test_text_draws_a_box_and_empty_text_draws_nothing(tmp_path):
    from snapdoc.imaging.annotations import Text

    p = tmp_path / "t.png"
    Image.new("RGB", (200, 100), "black").save(p)
    s = Step(str(p), annotations=[Text(10, 10, "Hello", color="#00FF00")])
    img = render_step(s)
    assert img.getpixel((11, 11)) != (0, 0, 0)  # semi-opaque background box
    assert img.getpixel((150, 80)) == (0, 0, 0)
    s.annotations = [Text(10, 10, "   ")]
    assert render_step(s).getpixel((11, 11)) == (0, 0, 0)


@pytest.mark.parametrize("ann_kind", ["badge", "text"])
def test_badge_and_text_round_trip(ann_kind):
    from snapdoc.imaging.annotations import Badge, Text

    ann = Badge(5, 6, 3, color="#112233", size=30) if ann_kind == "badge" else Text(5, 6, "hi", size=18)
    data = ann.to_dict()
    assert data["kind"] == ann_kind
    assert ANNOTATIONS.from_dict(data) == ann


# --- Marker: the free-form highlighter stroke (card 100) ---


def _white(size=(200, 120)):
    return Image.new("RGB", size, "white")


def test_marker_draws_along_path():
    out = draw_all(_white(), [Marker(points=[(20, 60), (100, 60), (180, 60)])])
    r, g, b = out.getpixel((60, 60))
    assert r > 200 and g > 200 and b < 200  # yellow-ish
    assert out.getpixel((60, 90)) == (255, 255, 255)  # 30 px away: untouched


def test_marker_keeps_text_black():
    img = _white()
    img.paste((0, 0, 0), (50, 55, 60, 65))  # a black "letter" under the stroke
    out = draw_all(img, [Marker(points=[(20, 60), (180, 60)])])
    assert out.getpixel((55, 60)) == (0, 0, 0)  # multiply: black stays black


def test_marker_overlap_not_darker():
    one = Marker(points=[(20, 60), (180, 60)])
    crossing = Marker(points=[(20, 60), (180, 60), (180, 61), (20, 61), (20, 60)])  # goes back over itself
    single = draw_all(_white(), [one]).getpixel((100, 60))
    assert draw_all(_white(), [crossing]).getpixel((100, 60)) == single


def test_marker_round_trip():
    m = Marker(points=[(1, 2), (30, 40)], width=12, color="#00FF00", opacity=0.3)
    import json

    back = ANNOTATIONS.from_dict(json.loads(json.dumps(m.to_dict())))
    assert back == m


def test_old_highlight_still_loads():
    h = ANNOTATIONS.from_dict({"kind": "highlight", "x": 10, "y": 10, "w": 50, "h": 20})
    assert isinstance(h, Highlight)
    r, g, b = draw_all(_white(), [h]).getpixel((30, 20))
    assert b < 200 and r > 200


def test_simplify_straight_line():
    pts = [(x, 50 + (x % 2) * 0) for x in range(1000)]
    kept = simplify(pts)
    assert len(kept) < 20 and kept[0] == pts[0] and kept[-1] == pts[-1]


def test_marker_single_point_dot():
    out = draw_all(_white(), [Marker(points=[(100, 60)], width=20)])
    assert out.getpixel((100, 60)) != (255, 255, 255)
    assert out.getpixel((100, 90)) == (255, 255, 255)


def test_marker_no_points():
    img = _white()
    assert draw_all(img, [Marker(points=[])]).tobytes() == img.tobytes()
