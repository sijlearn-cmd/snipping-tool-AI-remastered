from snapdoc.history import History
from snapdoc.imaging import Box


def box(x):
    return Box(x, 0, 10, 10)


def test_undo_redo_order():
    h = History()
    h.push("a", [])  # before mark 1
    h.push("a", [box(1)])  # before mark 2
    now = [box(1), box(2)]
    assert h.undo("a", now) == [box(1)]
    assert h.undo("a", [box(1)]) == []
    assert h.undo("a", []) is None
    assert h.redo("a", []) == [box(1)]
    assert h.redo("a", [box(1)]) == [box(1), box(2)]
    assert h.redo("a", now) is None


def test_new_push_clears_redo():
    h = History()
    h.push("a", [])
    h.undo("a", [box(1)])
    assert h.can_redo("a")
    h.push("a", [])
    assert not h.can_redo("a")


def test_max_size_drops_oldest():
    h = History(max=3)
    for i in range(5):
        h.push("a", [box(i)])
    got = []
    while (s := h.undo("a", [])) is not None:
        got.append(s[0].x)
    assert got == [4, 3, 2]


def test_snapshots_are_copies():
    h = History()
    marks = [box(1)]
    h.push("a", marks)
    marks[0].x = 99
    marks.append(box(2))
    assert h.undo("a", marks) == [box(1)]


def test_each_step_has_its_own_history():
    h = History()
    h.push("a", [])
    assert h.undo("b", []) is None
    assert h.can_undo("a")
    h.forget("a")
    assert not h.can_undo("a")
