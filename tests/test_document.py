"""Document: the Qt-free rules for adding, ordering and editing steps."""

import pytest
from PIL import Image

from snapdoc.document import Document
from snapdoc.imaging import Box, Resize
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
