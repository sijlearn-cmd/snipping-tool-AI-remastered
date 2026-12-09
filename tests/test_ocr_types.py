from snapdoc.ocr_types import TextBox


def test_sub_box_covers_span():
    box = TextBox("Mail: jane@example.com", 100, 50, 220, 20)
    x, y, w, h = box.sub_box(6, 22)
    assert x < 160  # "j" starts at 160 (10 px per character)
    assert x + w == 320
    assert (y, h) == (50, 20)


def test_sub_box_clamped_to_box():
    box = TextBox("jane@example.com rest", 100, 50, 210, 20)
    x, _, w, _ = box.sub_box(0, 16)
    assert x == 100
    assert x + w <= 310
