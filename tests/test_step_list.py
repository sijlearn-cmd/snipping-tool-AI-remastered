"""The step list panel: header with step commands, right-click menu, status dots."""

from __future__ import annotations

import json

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication, QMessageBox, QToolButton

from snapdoc import capture, session
from snapdoc.gui import main_window as mw
from snapdoc.gui import theme
from snapdoc.gui.step_list import StepListPanel
from snapdoc.imaging import Box
from snapdoc.model import Step


@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "check_supported", lambda *a, **k: None)
    qs = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    qtbot.addWidget(w)
    w.show()
    return w


def _steps(make_png, n=3, **extra):
    return [
        Step(id=f"s{i}", image_path=make_png(f"{i}.png", size=(80, 50)), caption=f"c{i}", extra=dict(extra))
        for i in range(n)
    ]


@pytest.fixture
def panel(qtbot):
    p = StepListPanel()
    qtbot.addWidget(p)
    p.show()
    return p


def test_header_counts_steps(panel, make_png):
    assert panel.title.text() == "Steps · 0"
    assert panel.title.property("role") == "body_strong"
    panel.set_steps(_steps(make_png, 3))
    assert panel.title.text() == "Steps · 3"
    panel.set_steps(_steps(make_png, 1))
    assert panel.title.text() == "Steps · 1"
    assert "drag to reorder" in panel.title.toolTip()


BUTTONS = {
    "duplicate": "duplicateRequested",
    "replace": "replaceRequested",
    "up": "moveRequested",
    "down": "moveRequested",
    "delete": "deleteRequested",
}


@pytest.mark.parametrize("name", list(BUTTONS))
def test_header_buttons_emit_signals(panel, make_png, qtbot, name):
    panel.set_steps(_steps(make_png, 3), current="s1")
    btn = panel.buttons[name]
    assert isinstance(btn, QToolButton) and (btn.width(), btn.height()) == (28, 28)
    assert btn.toolTip() and btn.focusPolicy() == Qt.TabFocus
    with qtbot.waitSignal(getattr(panel, BUTTONS[name])) as sig:
        btn.click()
    expected = {"up": [-1], "down": [1], "delete": [["s1"]]}.get(name, [])
    assert sig.args == expected
    assert "Del" in panel.buttons["delete"].toolTip()


def test_more_menu_has_auto_fit(panel, make_png, qtbot):
    assert not panel.buttons["more"].isEnabled()
    panel.set_steps(_steps(make_png, 2))
    assert panel.buttons["more"].focusPolicy() == Qt.TabFocus
    menu = panel.buttons["more"].menu()
    assert [a.text() for a in menu.actions()] == ["Auto-fit all…"]
    with qtbot.waitSignal(panel.autoFitRequested):
        menu.actions()[0].trigger()


def test_buttons_disabled_without_selection(panel, make_png):
    panel.set_steps(_steps(make_png, 2))
    for name in BUTTONS:
        assert panel.buttons[name].isEnabled()
    panel.list.clearSelection()
    panel.list.setCurrentItem(None)
    for name in BUTTONS:
        assert not panel.buttons[name].isEnabled()
    assert panel.buttons["more"].isEnabled()
    panel.set_steps([])
    assert not panel.buttons["more"].isEnabled()


def test_context_menu_items(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2))
    menu = panel._build_menu(panel.list.visualItemRect(panel.list.item(0)).center())
    shown = [a.text() if not a.isSeparator() else "-" for a in menu.actions()]
    assert shown == [
        "Copy image",
        "Copy caption",
        "Copy text",
        "-",
        "Duplicate",
        "Replace image…",
        "Move up",
        "Move down",
        "-",
        "Delete",
    ]
    by_text = {a.text(): a for a in menu.actions()}
    for text, sig in [
        ("Copy image", panel.copyImageRequested),
        ("Copy caption", panel.copyCaptionRequested),
        ("Duplicate", panel.duplicateRequested),
        ("Replace image…", panel.replaceRequested),
        ("Move up", panel.moveRequested),
        ("Move down", panel.moveRequested),
        ("Delete", panel.deleteRequested),
    ]:
        with qtbot.waitSignal(sig):
            by_text[text].trigger()


def test_status_dots_use_theme_tokens(panel, make_png, monkeypatch):
    import snapdoc.gui.step_list as sl

    assert not hasattr(sl, "STATUS_COLOURS")
    tokens = theme.current_tokens()
    for status, token in (("pass", "success"), ("fail", "danger"), ("blocked", "warning")):
        panel.set_steps(_steps(make_png, 1, status=status))
        img = panel.list.item(0).icon().pixmap(160, 96).toImage()
        assert img.pixelColor(12, 12).name() == tokens[token]
    monkeypatch.setattr(theme, "_current", {**tokens, "success": "#123456"})
    panel.set_steps(_steps(make_png, 1, status="pass"))
    img = panel.list.item(0).icon().pixmap(160, 96).toImage()
    assert img.pixelColor(12, 12).name() == "#123456"


def test_header_moves_step_in_window(window):
    for c in ("a", "b", "c"):
        window.add_image(Image.new("RGB", (50, 50)), caption=c)
    window.steps_panel.list.setCurrentRow(0)
    window.steps_panel.buttons["down"].click()
    assert [s.caption for s in window.doc.steps] == ["b", "a", "c"]
    saved = json.loads((window.doc.folder / session.SESSION_FILE).read_text())
    assert [s["caption"] for s in saved["steps"]] == ["b", "a", "c"]


# ---- card 55: compact rows, 2-line captions, icons follow the theme ----


def _app():
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    assert isinstance(app, QApplication)
    return app


def test_header_icons_retint_on_theme_change(panel):
    from snapdoc.colours import contrast_ratio

    def icon_pixel_colour(btn) -> str:
        img = btn.icon().pixmap(20, 20).toImage()
        for y in range(img.height()):
            for x in range(img.width()):
                c = img.pixelColor(x, y)
                if c.alpha() > 200:
                    return c.name()
        raise AssertionError("icon has no opaque pixel")

    for name in ("light", "dark", "light"):
        theme.apply_theme(_app(), name)
        panel.retint()
        bg = theme.current_tokens()["panel"]
        for key, btn in panel.buttons.items():
            colour = icon_pixel_colour(btn)
            want = theme.current_tokens()["text"]
            assert contrast_ratio(colour, want) < 1.05, (name, key)  # same colour, up to anti-alias rounding
            assert contrast_ratio(colour, bg) >= 3.0, (name, key)


def test_main_window_retints_step_header_on_theme_change(window):
    window._set_theme("dark")
    img = window.steps_panel.buttons["up"].icon().pixmap(20, 20).toImage()
    colours = {
        img.pixelColor(x, y).name()
        for x in range(20)
        for y in range(20)
        if img.pixelColor(x, y).alpha() > 200
    }
    assert theme.tokens("dark")["text"].lower() in colours


def test_long_caption_elides_to_two_lines_with_tooltip(panel, make_png):
    caption = "Enter a valid user name and password then press Sign in and wait " * 2
    caption = caption[:120]
    steps = _steps(make_png, 1)
    steps[0].caption = caption
    panel.set_steps(steps)
    item = panel.list.item(0)
    assert caption in item.toolTip()
    from snapdoc.gui.step_list import elide_lines

    lines = elide_lines(item.text(), panel.list.font(), 150, 2)
    assert len(lines) == 2 and lines[-1].endswith("…")
    assert len(elide_lines("short", panel.list.font(), 150, 2)) == 1


def test_no_horizontal_scrollbar(panel, make_png):
    steps = _steps(make_png, 4)
    steps[0].caption = "x" * 300
    panel.set_steps(steps)
    panel.resize(280, 400)
    assert panel.list.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff
    assert not panel.list.horizontalScrollBar().isVisible()


def test_compact_row_and_thumbnail_size(panel, make_png):
    from snapdoc.gui import step_list

    assert (step_list.THUMB.width(), step_list.THUMB.height()) == (96, 54)
    panel.set_steps(_steps(make_png, 2))
    assert panel.list.item(0).sizeHint().height() == step_list.ROW_HEIGHT
    assert panel.list.iconSize() == step_list.THUMB


def test_ten_rows_at_1280x800_five_visible(window):
    from PIL import Image

    window.resize(1280, 800)
    for i in range(10):
        window.add_image(Image.new("RGB", (320, 200)), f"step {i}")
    lst = window.steps_panel.list
    visible = sum(1 for i in range(10) if lst.viewport().rect().contains(lst.visualItemRect(lst.item(i))))
    assert visible >= 5


def test_status_dot_still_drawn(panel, make_png):
    steps = _steps(make_png, 1, status="fail")
    panel.set_steps(steps)
    theme.apply_theme(_app(), "light")
    panel.set_steps(steps)
    pm = panel.list.item(0).icon().pixmap(96, 54)
    px = pm.toImage().pixelColor(8, 8)
    assert px.name() == theme.current_tokens()["danger"].lower()


def _grab_edge(panel, row=0):
    panel.list.setCurrentRow(-1)  # no selection tint
    rect = panel.list.visualItemRect(panel.list.item(row))
    img = panel.list.viewport().grab().toImage()
    return img, rect


def test_fail_row_has_danger_edge(panel, make_png):
    panel.set_steps(_steps(make_png, 1, status="fail"))
    img, rect = _grab_edge(panel)
    danger = theme.current_tokens()["danger"].lower()
    for x in range(3):
        assert img.pixelColor(rect.left() + x, rect.center().y()).name() == danger
    assert img.pixelColor(rect.left() + 3, rect.center().y()).name() != danger


def test_no_status_no_edge(panel, make_png):
    panel.set_steps(_steps(make_png, 1))
    img, rect = _grab_edge(panel)
    bg = img.pixelColor(rect.right() - 2, rect.center().y()).name()
    assert img.pixelColor(rect.left(), rect.center().y()).name() == bg


def test_edge_follows_theme(panel, make_png, monkeypatch):
    panel.set_steps(_steps(make_png, 1, status="pass"))
    tokens = theme.current_tokens()
    monkeypatch.setattr(theme, "_current", {**tokens, "success": "#123456"})
    img, rect = _grab_edge(panel)
    assert img.pixelColor(rect.left() + 1, rect.center().y()).name() == "#123456"


def test_row_accessible_text(panel, make_png):
    panel.set_steps(_steps(make_png, 1, status="fail"))
    assert "Fail" in panel.list.item(0).data(Qt.AccessibleTextRole)
    panel.set_steps(_steps(make_png, 1))
    assert "Fail" not in (panel.list.item(0).data(Qt.AccessibleTextRole) or "")


# ---------- card 107: result buttons on every row ----------
def _wrapped(n_lines):
    """A caption that wraps to exactly n_lines at 150 px (found by growing it word by word)."""
    from snapdoc.gui.step_list import elide_lines

    font = QApplication.font()
    words, text = [], ""
    while True:
        words.append(f"word{len(words)}")
        text = " ".join(words)
        if len(elide_lines(text, font, 150, 99)) == n_lines:
            return text
        assert len(words) < 200


def test_caption_three_lines(panel):
    from snapdoc.gui import step_list

    assert step_list.CAPTION_LINES == 3
    lines = step_list.elide_lines(_wrapped(3), panel.list.font(), 150)
    assert len(lines) == 3 and not lines[-1].endswith("…")


def test_long_caption_tooltip(panel, make_png):
    from snapdoc.gui import step_list

    caption = _wrapped(3) + " and a much longer tail " * 6
    steps = _steps(make_png, 1)
    steps[0].caption = caption
    panel.set_steps(steps)
    lines = step_list.elide_lines(caption, panel.list.font(), 150)
    assert len(lines) == 3 and lines[-1].endswith("…")
    assert caption in panel.list.item(0).toolTip()


def test_row_buttons_min_size():
    from PySide6.QtCore import QRect

    from snapdoc.gui import step_list

    row = QRect(0, 0, 280, step_list.ROW_HEIGHT)
    rects = step_list.row_button_rects(row)
    assert list(rects) == ["pass", "fail", "blocked"]
    for r in rects.values():
        assert r.height() >= 28 and r.width() >= 24
        assert row.contains(r)


def _click_status(panel, qtbot, row, status):
    rect = panel.list.visualItemRect(panel.list.item(row))
    from snapdoc.gui import step_list

    r = step_list.row_button_rects(rect)[status]
    qtbot.mouseClick(panel.list.viewport(), Qt.LeftButton, pos=r.center())


def test_click_filled_status_clears(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2, status="pass"))
    got = []
    panel.statusRequested.connect(lambda sid, st: got.append((sid, st)))
    _click_status(panel, qtbot, 1, "pass")  # the filled one clears
    _click_status(panel, qtbot, 1, "fail")  # an outlined one sets
    assert got == [("s1", ""), ("s1", "fail")]


def test_letter_keys_set_status(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2))
    panel.list.setCurrentRow(1)
    panel.list.setFocus()
    got = []
    panel.statusRequested.connect(lambda sid, st: got.append((sid, st)))
    for key in (Qt.Key_P, Qt.Key_F, Qt.Key_B, Qt.Key_0):
        qtbot.keyClick(panel.list, key)
    assert got == [("s1", "pass"), ("s1", "fail"), ("s1", "blocked"), ("s1", "")]


def test_letter_keys_ignored_in_caption(window, make_png, qtbot):
    window.add_image(Image.new("RGB", (80, 50)), "x")
    window.editor.caption.setFocus()
    qtbot.keyClick(window.editor.caption, Qt.Key_P)
    assert window.doc.steps[0].extra.get("status", "") == ""


# ---------- card 128: undo deleting a step ----------
def _add_steps(window, captions="abc"):
    for c in captions:
        window.add_image(Image.new("RGB", (50, 50)), caption=c)


def _captions(window):
    return [s.caption for s in window.doc.steps]


def _select(window, *rows):
    lst = window.steps_panel.list
    lst.setCurrentRow(rows[0])
    for row in rows[1:]:
        lst.item(row).setSelected(True)


def test_undo_delete_button(window):
    _add_steps(window)
    panel = window.steps_panel
    assert not panel.undo_btn.isVisible()
    sid = window.doc.ids()[1]
    window.doc.set_status(sid, "fail")
    window.doc.set_note(sid, "actual", "boom")
    window.doc.add_annotation(sid, Box(1, 2, 3, 4))
    _select(window, 1)
    panel.buttons["delete"].click()
    assert _captions(window) == ["a", "c"]
    assert panel.undo_btn.isVisible() and panel.undo_btn.text() == "Undo delete"
    panel.undo_btn.click()
    assert _captions(window) == ["a", "b", "c"]
    step = window.doc.get(sid)
    assert step.extra == {"status": "fail", "actual": "boom"}
    assert step.annotations == [Box(1, 2, 3, 4)]
    assert panel.current_id() == sid
    assert not panel.undo_btn.isVisible()
    saved = json.loads((window.doc.folder / session.SESSION_FILE).read_text())
    assert [s["caption"] for s in saved["steps"]] == ["a", "b", "c"]


def test_undo_restores_several_steps_in_order(window, monkeypatch):
    asked = []
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: asked.append(a[2]) or QMessageBox.Yes)
    _add_steps(window, "abcd")
    _select(window, 2, 0)
    window.steps_panel.buttons["delete"].click()
    assert asked == ["Remove 2 steps?"]
    assert _captions(window) == ["b", "d"]
    window.steps_panel.undo_btn.click()
    assert _captions(window) == ["a", "b", "c", "d"]


@pytest.mark.parametrize(
    "rows, selected",
    [((0,), "b"), ((1,), "c"), ((3,), "c"), ((1, 2), "d"), ((3, 2), "b")],
)
def test_selection_after_delete(window, monkeypatch, rows, selected):
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.Yes)
    _add_steps(window, "abcd")
    _select(window, *rows)
    window.steps_panel.buttons["delete"].click()
    assert window.doc.get(window.steps_panel.current_id()).caption == selected


def test_selection_kept_when_another_step_is_deleted(window):
    _add_steps(window)
    _select(window, 2)
    window.step_flow.delete_steps([window.doc.ids()[0]])
    assert window.doc.get(window.steps_panel.current_id()).caption == "c"


@pytest.mark.parametrize("how", ["new", "open"])
def test_undo_cleared_on_new_session(window, how):
    _add_steps(window)
    first = window.doc.folder
    _select(window, 0)
    window.steps_panel.buttons["delete"].click()
    assert window.steps_panel.undo_btn.isVisible()
    if how == "new":
        window.sessions.new()
    else:
        window.sessions.load(first)
    assert not window.steps_panel.undo_btn.isVisible()
