"""Recent colours list and palettes (no Qt)."""

from __future__ import annotations

import pytest

from snapdoc.colours import (
    COLOUR_NAMES,
    HIGHLIGHT_PALETTE,
    PALETTE,
    WIDTH_PRESETS,
    RecentColours,
    colour_name,
    marker_width,
    normalise,
    palette_for,
    uses_width,
    width_label,
)


def test_palettes_are_valid_lower_case_hex():
    assert len(PALETTE) == 8 and len(HIGHLIGHT_PALETTE) == 4
    for c in (*PALETTE, *HIGHLIGHT_PALETTE):
        assert normalise(c) == c


def test_newest_first():
    rc = RecentColours()
    for c in ("#111111", "#222222", "#333333"):
        rc.use(c)
    assert rc.to_list() == ["#333333", "#222222", "#111111"]


def test_reuse_moves_to_front_without_duplicate():
    rc = RecentColours()
    for c in ("#111111", "#222222", "#111111"):
        rc.use(c)
    assert rc.to_list() == ["#111111", "#222222"]


def test_max_length_drops_oldest():
    rc = RecentColours(max=8)
    for i in range(10):
        rc.use(f"#00000{i}")
    assert len(rc) == 8
    assert rc.to_list()[0] == "#000009" and "#000000" not in rc.to_list()


def test_case_is_ignored_and_stored_lower():
    rc = RecentColours()
    rc.use("#E53935")
    rc.use("e53935")
    assert rc.to_list() == ["#e53935"]


def test_bad_colour_rejected():
    with pytest.raises(ValueError):
        RecentColours().use("red")


def test_round_trip_and_bad_saved_items_skipped():
    rc = RecentColours()
    for c in ("#111111", "#222222", "#333333"):
        rc.use(c)
    again = RecentColours.from_list(rc.to_list())
    assert again.to_list() == rc.to_list()
    assert RecentColours.from_list(["#AAAAAA", "junk", 5, "#aaaaaa"]).to_list() == ["#aaaaaa"]
    assert RecentColours.from_list(None).to_list() == []
    assert len(RecentColours.from_list([f"#00000{i}" for i in range(10)])) == 8


def test_contrast_ratio_known_values():
    from snapdoc.colours import contrast_ratio

    assert contrast_ratio("#000000", "#ffffff") == 21.0
    assert round(contrast_ratio("#777777", "#ffffff"), 2) == 4.48
    assert contrast_ratio("#123456", "#123456") == 1.0


def test_contrast_ratio_is_symmetric_and_validates():
    from snapdoc.colours import contrast_ratio

    assert contrast_ratio("#0f6cbd", "#ffffff") == contrast_ratio("#ffffff", "#0f6cbd")
    with pytest.raises(ValueError):
        contrast_ratio("nonsense", "#ffffff")


def test_palettes_unchanged():
    assert PALETTE == (
        "#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5", "#8e24aa", "#000000", "#ffffff",
    )  # fmt: skip
    assert HIGHLIGHT_PALETTE == ("#ffeb3b", "#76ff03", "#ff4081", "#40c4ff")


def test_every_palette_colour_has_a_name():
    assert [COLOUR_NAMES[c] for c in PALETTE] == [
        "Red", "Orange", "Yellow", "Green", "Blue", "Purple", "Black", "White",
    ]  # fmt: skip
    assert [COLOUR_NAMES[c] for c in HIGHLIGHT_PALETTE] == [
        "Highlight yellow", "Highlight green", "Highlight pink", "Highlight blue",
    ]  # fmt: skip
    assert len(COLOUR_NAMES) == 12


def test_colour_name_fallback_and_errors():
    assert colour_name("#E53935") == "Red"
    assert colour_name("e53935") == "Red"
    assert colour_name("#123abc") == "#123ABC"
    with pytest.raises(ValueError):
        colour_name("nope")


@pytest.mark.parametrize(
    ("tool_id", "expected"),
    [
        ("highlight", HIGHLIGHT_PALETTE),
        *[(t, PALETTE) for t in ("box", "ellipse", "line", "arrow", "badge", "text")],
        *[(t, ()) for t in ("select", "redact", "crop", "unknown", "")],
    ],
)
def test_palette_for_tools(tool_id, expected):
    assert palette_for(tool_id) == expected


@pytest.mark.parametrize(
    ("tool_id", "expected"),
    [("box", True), ("ellipse", True), ("line", True), ("arrow", True), ("highlight", True)]
    + [(t, False) for t in ("badge", "text", "select", "redact", "crop", "x")],
)
def test_uses_width(tool_id, expected):
    assert uses_width(tool_id) is expected


def test_width_presets_and_labels():
    assert WIDTH_PRESETS == (("Thin", 2), ("Medium", 4), ("Thick", 6), ("Extra thick", 10))
    assert width_label(4) == "Medium"
    assert width_label(10) == "Extra thick"
    assert width_label(7) == "7 px"


def test_highlight_uses_width():
    assert uses_width("highlight")
    assert marker_width(4) == 18  # Medium line width -> M highlighter
    assert marker_width(2) < marker_width(4) < marker_width(6) < marker_width(10)
