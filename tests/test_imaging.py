"""Non-destructive editing: annotations and operations, their registry and rendering."""

import pytest
from PIL import Image

from snapdoc.imaging import (
    ANNOTATIONS,
    OPERATIONS,
    Box,
    Highlight,
    Resize,
    has_edits,
    render_step,
    rendered_path,
)
from snapdoc.imaging.registry import Unknown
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
