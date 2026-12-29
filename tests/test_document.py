"""Document: the Qt-free rules for adding, ordering and editing steps."""

from pathlib import Path

import pytest
from PIL import Image

from snapdoc.document import Document
from snapdoc.imaging import Box, Crop, Resize
from snapdoc.imaging.operations import apply_all
from snapdoc.model import ReportSettings


@pytest.fixture
def doc(tmp_path):
    d = Document.new(tmp_path)
    for c in "abc":
        d.add_image(Image.new("RGB", (40, 30)), caption=c)
    return d


def captions(d):
    return [s.caption for s in d.steps]


def test_add_image_stores_png(doc):
    assert captions(doc) == ["a", "b", "c"]
    assert all(s.image_path.endswith(".png") for s in doc.steps)


def test_ids_are_unique(doc):
    assert len(set(doc.ids())) == 3


def test_move(doc):
    assert doc.move(doc.steps[2].id, -1)
    assert captions(doc) == ["a", "c", "b"]
    assert not doc.move(doc.steps[0].id, -1)  # already first


def test_reorder(doc):
    doc.reorder(list(reversed(doc.ids())))
    assert captions(doc) == ["c", "b", "a"]
    with pytest.raises(ValueError):
        doc.reorder(doc.ids()[:2])


def test_remove(doc):
    doc.remove([doc.steps[1].id])
    assert captions(doc) == ["a", "c"]


def test_edits_round_trip_through_save(doc):
    sid = doc.steps[0].id
    doc.set_caption(sid, "new")
    doc.add_annotation(sid, Box(1, 2, 3, 4))
    doc.set_operations(sid, [Resize(max_width=20)])
    doc.save()
    again = Document.open(doc.folder)
    s = again.get(sid)
    assert s.caption == "new"
    assert s.annotations == [Box(1, 2, 3, 4)]
    assert s.operations == [Resize(max_width=20)]


def test_new_carries_over_tester_not_title(tmp_path):
    old = ReportSettings(title="Run 1", tester="Ann", environment="Staging", template="a4")
    d = Document.new(tmp_path, carry_over=old)
    assert (d.settings.tester, d.settings.environment, d.settings.template) == ("Ann", "Staging", "a4")
    assert d.settings.title != "Run 1"


def test_set_status_and_clear(doc):
    sid = doc.ids()[0]
    doc.set_status(sid, "fail")
    assert doc.get(sid).extra["status"] == "fail"
    doc.set_status(sid, "")
    assert "status" not in doc.get(sid).extra
    with pytest.raises(ValueError):
        doc.set_status(sid, "maybe")


def test_set_note_and_clear(doc):
    sid = doc.ids()[0]
    doc.set_note(sid, "expected", "Cart shows 1 item")
    doc.set_note(sid, "actual", "Cart is empty")
    assert doc.get(sid).extra == {"expected": "Cart shows 1 item", "actual": "Cart is empty"}
    doc.set_note(sid, "actual", "")
    assert doc.get(sid).extra == {"expected": "Cart shows 1 item"}
    with pytest.raises(ValueError):
        doc.set_note(sid, "status", "pass")  # status has its own setter


def test_status_and_notes_survive_save_and_reopen(doc):
    sid = doc.ids()[1]
    doc.set_status(sid, "blocked")
    doc.set_note(sid, "expected", "Login works")
    doc.settings.test_case_id = "TC-7"
    doc.save()
    again = Document.open(doc.folder)
    assert again.get(sid).extra == {"status": "blocked", "expected": "Login works"}
    assert again.settings.test_case_id == "TC-7"
    assert again.steps[0].extra == {}  # untouched steps have no status


def test_move_and_remove_annotation(doc):
    sid = doc.steps[0].id
    doc.add_annotation(sid, Box(1, 2, 3, 4))
    doc.add_annotation(sid, Box(10, 10, 5, 5))
    doc.move_annotation(sid, 0, 5, -1)
    assert doc.steps[0].annotations == [Box(6, 1, 3, 4), Box(10, 10, 5, 5)]
    doc.remove_annotation(sid, 0)
    assert doc.steps[0].annotations == [Box(10, 10, 5, 5)]
    assert len(doc.steps) == 3  # deleting a mark never deletes a step
    doc.save()
    assert Document.open(doc.folder).steps[0].annotations == [Box(10, 10, 5, 5)]


def test_next_badge_number_counts_per_step_and_survives_reopen(doc):
    from snapdoc.imaging.annotations import Badge

    a, b = doc.steps[0].id, doc.steps[1].id
    assert doc.next_badge_number(a) == 1
    doc.add_annotation(a, Badge(1, 1, doc.next_badge_number(a)))
    doc.add_annotation(a, Badge(2, 2, doc.next_badge_number(a)))
    assert doc.next_badge_number(a) == 3
    assert doc.next_badge_number(b) == 1  # numbering is per step
    doc.save()
    reopened = Document.open(doc.folder)
    assert reopened.next_badge_number(a) == 3


def test_restyle_changes_only_given_fields_and_skips_missing_ones(doc):
    from snapdoc.imaging.annotations import Highlight, Redact

    sid = doc.steps[0].id
    doc.add_annotation(sid, Box(1, 2, 3, 4))
    doc.add_annotation(sid, Highlight(5, 5, 9, 9))
    doc.add_annotation(sid, Redact(0, 0, 4, 4))
    assert doc.restyle_annotation(sid, 0, color="#1E88E5")
    assert doc.steps[0].annotations[0] == Box(1, 2, 3, 4, color="#1e88e5", width=4)  # width kept
    assert doc.restyle_annotation(sid, 0, width=8)
    assert doc.steps[0].annotations[0].color == "#1e88e5" and doc.steps[0].annotations[0].width == 8
    assert doc.restyle_annotation(sid, 1, color="#00ff00", width=7)  # Highlight has no width: ignored
    assert doc.steps[0].annotations[1] == Highlight(5, 5, 9, 9, color="#00ff00")
    assert not doc.restyle_annotation(sid, 2, color="#00ff00", width=7)  # Redact has neither
    assert not doc.restyle_annotation(sid, 0, color="#1e88e5")  # no change


def test_undo_after_clear_restores_all_marks(doc):
    s = doc.add_image(Image.new("RGB", (50, 50)))
    for x in (1, 2, 3):
        doc.add_annotation(s.id, Box(x, 0, 5, 5))
    doc.clear_annotations(s.id)
    assert s.annotations == []
    assert doc.undo(s.id)
    assert [m.x for m in s.annotations] == [1, 2, 3]


def test_undo_redo_add_move_delete_and_new_edit_clears_redo(doc):
    s = doc.add_image(Image.new("RGB", (50, 50)))
    t = doc.add_image(Image.new("RGB", (50, 50)))
    for x in (1, 2, 3):
        doc.add_annotation(s.id, Box(x, 0, 5, 5))
    doc.undo(s.id)
    doc.undo(s.id)
    assert len(s.annotations) == 1
    doc.redo(s.id)
    assert len(s.annotations) == 2
    doc.move_annotation(s.id, 0, 10, 0)
    assert s.annotations[0].x == 11
    doc.undo(s.id)
    assert s.annotations[0].x == 1
    doc.remove_annotation(s.id, 0)
    assert not doc.redo(s.id)  # a new edit cleared redo
    doc.undo(s.id)
    assert len(s.annotations) == 2
    assert not doc.undo(t.id)  # other steps are untouched


def test_undo_after_restyle_restores_old_colour(doc):
    sid = doc.steps[0].id
    doc.add_annotation(sid, Box(1, 2, 3, 4))
    doc.restyle_annotation(sid, 0, color="#1E88E5", width=9)
    assert doc.steps[0].annotations[0].color == "#1e88e5"
    assert doc.undo(sid)
    assert doc.steps[0].annotations[0] == Box(1, 2, 3, 4)  # old colour and width back
    assert doc.redo(sid) and doc.steps[0].annotations[0].color == "#1e88e5"
    assert not doc.restyle_annotation(sid, 0, color="#1e88e5")  # no-op leaves no undo step
    assert doc.undo(sid) and doc.steps[0].annotations[0] == Box(1, 2, 3, 4)


def test_duplicate_inserts_independent_copy_right_after(doc):
    first = doc.steps[0]
    doc.add_annotation(first.id, Box(5, 5, 20, 20))
    doc.set_status(first.id, "fail")
    doc.set_note(first.id, "actual", "boom")
    copy = doc.duplicate(first.id)
    assert doc.ids()[:3] == [first.id, copy.id, doc.steps[2].id]
    assert captions(doc) == ["a", "a", "b", "c"]
    assert copy.id != first.id
    assert copy.image_path != first.image_path
    assert Path(copy.image_path).exists()
    assert len(copy.annotations) == 1
    assert copy.extra == first.extra
    # edits to the copy leave the original alone
    doc.set_caption(copy.id, "changed")
    doc.set_note(copy.id, "actual", "other")
    doc.add_annotation(copy.id, Box(1, 1, 5, 5))
    assert first.caption == "a"
    assert first.extra["actual"] == "boom"
    assert len(first.annotations) == 1


def test_replace_image_keeps_caption_status_notes(doc):
    s = doc.steps[1]
    doc.set_status(s.id, "pass")
    doc.set_note(s.id, "expected", "ok")
    old_path = s.image_path
    doc.add_annotation(s.id, Box(5, 5, 20, 20))
    doc.replace_image(s.id, Image.new("RGB", (80, 60), "red"))
    assert s.caption == "b"
    assert s.extra["status"] == "pass" and s.extra["expected"] == "ok"
    assert s.image_path != old_path and Path(old_path).exists()  # old PNG stays as a backup
    assert s.annotations == []  # size changed: marks no longer fit
    assert doc.index(s.id) == 1


def test_replace_image_same_size_keeps_marks(doc):
    s = doc.steps[0]
    doc.add_annotation(s.id, Box(5, 5, 20, 20))
    doc.replace_image(s.id, Image.new("RGB", (40, 30), "blue"))
    assert len(s.annotations) == 1


def test_replace_other_size_drops_crop(doc):
    s = doc.steps[1]
    doc.set_operations(s.id, [Crop(10, 10, 20, 15), Resize(max_width=1000)])
    doc.set_status(s.id, "fail")
    doc.set_note(s.id, "expected", "ok")
    doc.set_note(s.id, "actual", "boom")
    doc.replace_image(s.id, Image.new("RGB", (500, 400), "red"))
    assert s.operations == [Resize(max_width=1000)]  # only the crop is tied to the old pixels
    with Image.open(s.image_path) as im:
        assert apply_all(im, s.operations).size == (500, 400)  # the whole new picture shows
    assert s.caption == "b"
    assert s.extra["status"] == "fail"
    assert s.extra["expected"] == "ok" and s.extra["actual"] == "boom"
    assert doc.index(s.id) == 1


def test_replace_same_size_keeps_crop(doc):
    s = doc.steps[0]
    doc.set_operations(s.id, [Crop(5, 5, 20, 15)])
    doc.add_annotation(s.id, Box(5, 5, 20, 20))
    doc.replace_image(s.id, Image.new("RGB", (40, 30), "blue"))
    assert s.operations == [Crop(5, 5, 20, 15)]
    assert s.annotations == [Box(5, 5, 20, 20)]


def test_replace_missing_file_keeps_marks_drops_crop(doc):
    s = doc.steps[0]
    doc.set_operations(s.id, [Crop(5, 5, 20, 15), Resize(max_width=1000)])
    doc.add_annotation(s.id, Box(5, 5, 20, 20))
    Path(s.image_path).unlink()
    doc.replace_image(s.id, Image.new("RGB", (500, 400), "red"))
    assert s.annotations == [Box(5, 5, 20, 20)]  # redactions are never dropped silently
    assert s.operations == [Resize(max_width=1000)]  # a kept crop could cut the picture to a sliver
    assert Path(s.image_path).is_file()


def test_duplicate_and_replace_survive_save_and_reopen(doc):
    first = doc.steps[0]
    copy = doc.duplicate(first.id)
    doc.replace_image(copy.id, Image.new("RGB", (10, 10)))
    doc.save()
    again = Document.open(doc.folder)
    assert again.ids() == doc.ids()
    assert Image.open(again.get(copy.id).image_path).size == (10, 10)
    assert Image.open(again.get(first.id).image_path).size == (40, 30)


def test_add_annotations_single_undo(doc):
    s = doc.add_image(Image.new("RGB", (50, 50)))
    doc.add_annotation(s.id, Box(9, 9, 1, 1))
    doc.add_annotations(s.id, [Box(1, 0, 5, 5), Box(2, 0, 5, 5), Box(3, 0, 5, 5)])
    assert len(s.annotations) == 4
    assert doc.undo(s.id)
    assert [m.x for m in s.annotations] == [9]


def test_add_annotations_empty_is_noop(doc):
    s = doc.add_image(Image.new("RGB", (50, 50)))
    doc.add_annotations(s.id, [])
    assert s.annotations == []
    assert not doc.undo(s.id)


SOURCE = {"kind": "button", "name": "Add to Cart"}


def test_caption_source_stored_and_saved(tmp_path):
    d = Document.new(tmp_path)
    step = d.add_image(Image.new("RGB", (40, 30)), "Click “Add to Cart”", SOURCE)
    assert d.caption_source(step.id) == SOURCE
    d.save()
    again = Document.open(d.folder)
    assert again.caption_source(again.steps[0].id) == SOURCE


def test_edit_clears_caption_source(tmp_path):
    d = Document.new(tmp_path)
    step = d.add_image(Image.new("RGB", (40, 30)), "Click “Add to Cart”", SOURCE)
    d.set_caption(step.id, "Add the shoes to the basket")
    assert d.caption_source(step.id) is None


def test_same_caption_keeps_source(tmp_path):
    d = Document.new(tmp_path)
    step = d.add_image(Image.new("RGB", (40, 30)), "Click “Add to Cart”", SOURCE)
    d.set_caption(step.id, "Click “Add to Cart”")
    assert d.caption_source(step.id) == SOURCE


def test_old_session_without_source(tmp_path):
    d = Document.new(tmp_path)
    d.add_image(Image.new("RGB", (40, 30)), "plain")
    d.save()
    again = Document.open(d.folder)
    assert again.caption_source(again.steps[0].id) is None
    assert "caption_source" not in (d.folder / "session.json").read_text(encoding="utf-8")


def test_duplicate_copies_caption_source(tmp_path):
    d = Document.new(tmp_path)
    step = d.add_image(Image.new("RGB", (40, 30)), "Click “Add to Cart”", SOURCE)
    twin = d.duplicate(step.id)
    assert d.caption_source(twin.id) == SOURCE
    d.set_caption(twin.id, "other")
    assert d.caption_source(step.id) == SOURCE  # a deep copy, not shared


def test_restore_removed_steps(doc):
    a, b, c = doc.ids()
    doc.set_status(b, "fail")
    doc.set_note(b, "actual", "boom")
    doc.add_annotation(b, Box(1, 2, 3, 4))
    assert not doc.can_restore
    assert doc.restore_removed() == []
    doc.remove([b])
    doc.remove([c, a])  # one batch, given out of order
    assert doc.steps == [] and doc.can_restore
    assert doc.restore_removed() == [a, c]  # latest delete first
    assert captions(doc) == ["a", "c"]
    assert doc.restore_removed() == [b]
    assert captions(doc) == ["a", "b", "c"]
    step = doc.get(b)
    assert step.extra == {"status": "fail", "actual": "boom"}
    assert step.annotations == [Box(1, 2, 3, 4)]
    assert not doc.can_restore
    doc.remove(["nope"])
    assert not doc.can_restore
