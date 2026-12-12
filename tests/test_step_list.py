"""The step list panel: header with step commands, right-click menu, status dots."""

from __future__ import annotations

import json

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QToolButton

from snapdoc import capture, session
from snapdoc.gui import main_window as mw
from snapdoc.gui import theme
from snapdoc.gui.step_list import StepListPanel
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
    assert 84 <= panel.list.item(0).sizeHint().height() <= 92  # room for 3 lines + buttons
    assert panel.list.iconSize() == step_list.THUMB


def test_ten_rows_at_1280x800_seven_visible(window):
    from PIL import Image

    window.resize(1280, 800)
    for i in range(10):
        window.add_image(Image.new("RGB", (320, 200)), f"step {i}")
    lst = window.steps_panel.list
    visible = sum(1 for i in range(10) if lst.viewport().rect().contains(lst.visualItemRect(lst.item(i))))
    assert visible >= 7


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


# ---------- card 107: whole caption and result buttons on every row ----------
def _three_line_text(font, width):
    """A caption that needs exactly three lines at `width`."""
    from snapdoc.gui.step_list import elide_lines

    words, text = [], ""
    while len(elide_lines(text, font, width, 10)) < 3:
        words.append("word")
        text = " ".join(words)
    return text


def test_caption_three_lines(panel, make_png):
    from snapdoc.gui import step_list
    from snapdoc.gui.step_list import elide_lines

    assert step_list.CAPTION_LINES == 3
    font = panel.list.font()
    text = _three_line_text(font, 150)
    assert len(elide_lines(text, font, 150)) == 3
    assert not elide_lines(text, font, 150)[-1].endswith("…")  # nothing is lost
    long = text * 3
    lines = elide_lines(long, font, 150)
    assert len(lines) == 3 and lines[-1].endswith("…")


def test_long_caption_tooltip(panel, make_png):
    steps = _steps(make_png, 1)
    steps[0].caption = "Enter a valid user name and password then press Sign in. " * 6
    panel.set_steps(steps)
    assert steps[0].caption in panel.list.item(0).toolTip()


def test_row_buttons_min_size(panel, make_png):
    panel.set_steps(_steps(make_png, 2))
    for sid in panel.ids():
        btns = panel.row_buttons(sid)
        assert set(btns) == {"pass", "fail", "blocked"}
        for b in btns.values():
            assert b.height() >= 28 and b.width() >= 24
            assert b.toolTip()
    assert "Pass" in panel.row_buttons("s0")["pass"].text()
    assert "Fail" in panel.row_buttons("s0")["fail"].text()


def test_click_filled_status_clears(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2, status="pass"))
    with qtbot.waitSignal(panel.statusRequested) as sig:
        panel.row_buttons("s1")["pass"].click()  # filled: clears
    assert sig.args == ["s1", ""]
    with qtbot.waitSignal(panel.statusRequested) as sig:
        panel.row_buttons("s1")["fail"].click()  # outlined: sets
    assert sig.args == ["s1", "fail"]
    # the filled button is the one for the step's status
    assert panel.row_buttons("s0")["pass"].property("filled") is True
    assert panel.row_buttons("s0")["fail"].property("filled") is False


def test_letter_keys_set_status(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2))
    panel.list.setCurrentRow(1)
    panel.list.setFocus()
    for key, want in ((Qt.Key_P, "pass"), (Qt.Key_F, "fail"), (Qt.Key_B, "blocked"), (Qt.Key_0, "")):
        with qtbot.waitSignal(panel.statusRequested) as sig:
            qtbot.keyClick(panel.list, key)
        assert sig.args == ["s1", want]


def test_letter_keys_ignored_in_caption(window, qtbot):
    window.add_image(Image.new("RGB", (200, 100)), "c")
    window.editor.header.caption.setFocus()
    qtbot.keyClicks(window.editor.header.caption, "p")
    assert "status" not in window.doc.steps[0].extra


def test_real_mouse_click_reaches_row_button(panel, make_png, qtbot):
    panel.set_steps(_steps(make_png, 2))
    with qtbot.waitSignal(panel.statusRequested) as sig:
        qtbot.mouseClick(panel.row_buttons("s1")["fail"], Qt.LeftButton)
    assert sig.args == ["s1", "fail"]


def test_row_button_is_found_under_the_pointer(panel, make_png, qtbot):
    """A real mouse click goes to the widget under the pointer, so the buttons must be hit-testable."""
    panel.set_steps(_steps(make_png, 2))
    qtbot.wait(50)  # the list places its row widgets when it next lays out
    btn = panel.row_buttons("s1")["fail"]
    pos = panel.list.viewport().mapFromGlobal(btn.mapToGlobal(btn.rect().center()))
    assert panel.list.viewport().childAt(pos) is btn


def test_click_beside_buttons_selects_row(panel, make_png, qtbot):
    """The row's widget ignores clicks outside its buttons, so they reach the list (select / drag)."""
    panel.set_steps(_steps(make_png, 2))
    panel.list.setCurrentRow(0)
    rect = panel.list.visualItemRect(panel.list.item(1))
    pos = rect.topLeft() + type(rect.topLeft())(20, 10)
    child = panel.list.viewport().childAt(pos)
    qtbot.mouseClick(
        child or panel.list.viewport(),
        Qt.LeftButton,
        pos=child.mapFrom(panel.list.viewport(), pos) if child else pos,
    )
    assert panel.current_id() == "s1"
