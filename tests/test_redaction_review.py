import json

from PIL import Image

from snapdoc.document import Document
from snapdoc.imaging.annotations import Redact
from snapdoc.redaction_review import Review
from snapdoc.sensitive import Finding


def findings():
    return [
        Finding("email", "Email", "SECRET-ONE@x.io", 1, 1, 20, 10),
        Finding("card", "Card", "SECRET-TWO", 50, 40, 30, 10),
        Finding("phone", "Phone", "SECRET-THREE", 100, 80, 30, 10),
    ]


def test_all_accepted_by_default():
    r = Review("s1", findings())
    assert r.counts() == (3, 3)
    assert all(p.accepted for p in r.proposals)
    r.reject_all()
    assert r.counts() == (0, 3)
    r.accept_all()
    assert r.counts() == (3, 3)


def test_toggle_and_to_marks_black_padded():
    r = Review("s1", findings())
    r.toggle(1)
    assert r.counts() == (2, 3)
    marks = r.to_marks()
    assert len(marks) == 2
    assert all(isinstance(m, Redact) and m.mode == "black" for m in marks)
    # first finding is at (1, 1): padding is clamped at 0
    assert (marks[0].x, marks[0].y, marks[0].w, marks[0].h) == (0, 0, 23, 13)
    assert (marks[1].x, marks[1].y, marks[1].w, marks[1].h) == (98, 78, 34, 14)


def test_hit():
    r = Review("s1", findings())
    assert r.hit(55, 45) == 1
    assert r.hit(300, 300) is None
    assert r.hit(5, 5) == 0


def test_session_has_no_finding_text(tmp_path):
    d = Document.new(tmp_path)
    s = d.add_image(Image.new("RGB", (200, 100)))
    r = Review(s.id, findings())
    d.add_annotations(s.id, r.to_marks())
    d.save()
    raw = (d.folder / "session.json").read_text(encoding="utf-8")
    assert "SECRET" not in raw
    assert len(json.loads(raw)["steps"][0]["annotations"]) == 3


def test_summary_counts():
    from snapdoc.redaction_review import summary

    a, b, empty = Review("a", findings()), Review("b", findings()[:1]), Review("c", [])
    a.toggle(0)
    assert summary([a, b, empty]) == (4, 2, 3)  # findings, steps with findings, selected
    assert summary([]) == (0, 0, 0)
