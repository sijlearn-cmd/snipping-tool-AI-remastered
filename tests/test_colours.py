"""Recent colours list and palettes (no Qt)."""

from __future__ import annotations

import pytest

from snapdoc.colours import HIGHLIGHT_PALETTE, PALETTE, RecentColours, normalise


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
