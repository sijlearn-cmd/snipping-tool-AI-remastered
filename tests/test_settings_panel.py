"""Settings panel: report layout controls (card 36). The file dialog is monkeypatched."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog

from snapdoc.export import templates
from snapdoc.gui.settings_panel import SettingsPanel
from snapdoc.model import ReportSettings


@pytest.fixture
def panel(qtbot, tmp_path):
    p = SettingsPanel(templates.available(None), QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat))
    qtbot.addWidget(p)
    p.set_settings(ReportSettings())
    return p


def _pick(monkeypatch, path):
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: (str(path), ""))


def test_layout_controls_write_settings(panel):
    with_changed = []
    panel.changed.connect(lambda: with_changed.append(1))
    panel.f_cover.setChecked(True)
    panel.f_toc.setChecked(True)
    panel.f_per_page.setCurrentIndex(panel.f_per_page.findData(2))
    assert panel.settings.cover_page is True
    assert panel.settings.table_of_contents is True
    assert panel.settings.steps_per_page == 2
    assert len(with_changed) == 3  # each edit autosaves via `changed`


def test_logo_choose_and_clear(panel, monkeypatch, tmp_path):
    logo = tmp_path / "brand.png"
    Image.new("RGB", (40, 20), "red").save(logo)
    _pick(monkeypatch, logo)
    panel.f_logo_choose.click()
    assert panel.settings.logo_path == str(logo)
    assert panel.f_logo_name.text() == "brand.png"
    assert panel.f_logo_warning.isHidden()
    panel.f_logo_clear.click()
    assert panel.settings.logo_path == ""
    assert panel.f_logo_name.text() == "No logo"


def test_bad_logo_shows_warning_not_set(panel, monkeypatch, tmp_path):
    bad = tmp_path / "notes.png"
    bad.write_text("not an image")
    _pick(monkeypatch, bad)
    panel.f_logo_choose.click()
    assert panel.settings.logo_path == ""
    assert not panel.f_logo_warning.isHidden()
    assert "notes.png" in panel.f_logo_warning.text()


def test_set_settings_shows_layout_values(panel, tmp_path):
    s = ReportSettings(cover_page=True, table_of_contents=True, steps_per_page=2)
    s.logo_path = str(tmp_path / "acme.png")
    panel.set_settings(s)
    assert panel.f_cover.isChecked() and panel.f_toc.isChecked()
    assert panel.f_per_page.currentData() == 2
    assert panel.f_logo_name.text() == "acme.png"
    assert panel.settings is s


# ---- card 51: one always-visible collapse/expand button ----
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402


def _shown(panel):
    panel.show()
    panel.resize(320, 600)
    return panel


def test_header_row_has_title_and_button(panel):
    _shown(panel)
    title = panel.title_label
    assert title.text() == "Report settings" and title.property("role") == "body_strong"
    assert isinstance(title, QLabel)
    btn = panel.chevron
    assert (btn.width(), btn.height()) == (32, 32)
    assert btn.arrowType() == Qt.RightArrow
    assert btn.toolTip() == btn.accessibleName() == "Hide report settings"
    assert btn.geometry().right() > title.geometry().right()  # button at the right end
    assert abs(btn.geometry().center().y() - title.geometry().center().y()) <= 16  # one row


def test_collapsed_button_is_visible_and_clickable(panel, qapp):
    from snapdoc.gui import theme

    theme.apply_theme(qapp, "dark")  # the real style sheet adds group box padding: it must still fit
    try:
        _check_collapsed_button(panel)
    finally:
        qapp.setStyleSheet("")


def _check_collapsed_button(panel):
    _shown(panel)
    panel.chevron.click()
    assert panel.is_collapsed() and panel.chevron.isVisible()
    assert panel.chevron.width() >= 24 and panel.chevron.height() >= 24
    assert panel.chevron.arrowType() == Qt.LeftArrow
    assert panel.rect().contains(panel.chevron.geometry())  # not clipped by the strip
    assert panel.chevron.geometry().top() < 40  # at the top of the strip
    panel.chevron.click()
    assert not panel.is_collapsed() and panel.body.isVisible()


def test_collapsed_state_after_restart_shows_button(panel, qtbot):
    panel.chevron.click()
    again = SettingsPanel(templates.available(None), panel.qs)
    qtbot.addWidget(again)
    _shown(again)
    assert again.is_collapsed() and again.chevron.isVisible()
    assert again.chevron.width() >= 24 and again.chevron.height() >= 24


def test_button_tooltips_follow_state(panel):
    panel.chevron.click()
    assert panel.chevron.toolTip() == panel.chevron.accessibleName() == "Show report settings"
    panel.chevron.click()
    assert panel.chevron.toolTip() == panel.chevron.accessibleName() == "Hide report settings"


def test_button_works_by_keyboard(panel, qtbot):
    _shown(panel)
    assert panel.chevron.focusPolicy() & Qt.TabFocus
    panel.chevron.setFocus()
    qtbot.keyClick(panel.chevron, Qt.Key_Space)
    assert panel.is_collapsed()
    qtbot.keyClick(panel.chevron, Qt.Key_Space)
    assert not panel.is_collapsed()


# ---- card 56: three boxes, labels above fields, scrolling ----
from PySide6.QtWidgets import QAbstractScrollArea, QCheckBox, QGroupBox  # noqa: E402


def _boxes(panel):
    return panel.body.widget().findChildren(QGroupBox, options=Qt.FindDirectChildrenOnly)


def _label_for(panel, text):
    return next(label for label in panel.body.widget().findChildren(QLabel) if label.text() == text)


def test_three_boxes_in_order(panel):
    _shown(panel)
    boxes = sorted(_boxes(panel), key=lambda b: b.mapTo(panel, b.rect().topLeft()).y())
    assert [b.title() for b in boxes] == ["Report", "Layout", "Watermark"]
    expect = {
        "Report": [panel.f_title, panel.f_case, panel.f_tester, panel.f_env, panel.f_desc],
        "Layout": [
            panel.f_header,
            panel.f_footer,
            panel.f_template,
            panel.f_cover,
            panel.f_toc,
            panel.f_per_page,
            panel.f_logo_choose,
            panel.f_ts,
            panel.f_pn,
            panel.f_env_info,
        ],
        "Watermark": [panel.f_wm_on, panel.f_wm_text],
    }
    for box in boxes:
        widgets = expect[box.title()]
        assert all(box.isAncestorOf(w) for w in widgets)
        ys = [w.mapTo(panel, w.rect().topLeft()).y() for w in widgets]
        assert ys == sorted(ys)  # in the order the card lists them
        assert box.property("role") == "body_strong"


def test_labels_above_fields(panel):
    _shown(panel)
    pairs = {
        "Title": panel.f_title,
        "Test case ID": panel.f_case,
        "Tester": panel.f_tester,
        "Environment": panel.f_env,
        "Description": panel.f_desc,
        "Header": panel.f_header,
        "Footer": panel.f_footer,
        "Template": panel.f_template,
        "Screenshots per page": panel.f_per_page,
        "Watermark text": panel.f_wm_text,
    }
    for text, field in pairs.items():
        label = _label_for(panel, text)
        lt, ft = label.mapTo(panel, label.rect().topLeft()), field.mapTo(panel, field.rect().topLeft())
        assert lt.y() + label.height() <= ft.y() + 1, text  # label ends where the field starts
        assert abs(lt.x() - ft.x()) <= 2, text  # same left edge
    for box in (panel.f_cover, panel.f_toc, panel.f_wm_on, panel.f_ts, panel.f_pn, panel.f_env_info):
        assert isinstance(box, QCheckBox) and box.text()  # label stays beside the box


def test_logo_row_is_compact(panel):
    _shown(panel)
    row = panel.f_logo_choose.parentWidget()
    assert row.height() <= panel.f_logo_choose.sizeHint().height() + 8
    assert panel.f_logo_warning.isHidden()


def test_panel_scrolls_when_short_and_header_stays(panel, qapp):
    panel.show()
    panel.resize(320, 260)
    qapp.processEvents()
    area = panel.body
    assert isinstance(area, QAbstractScrollArea)
    assert area.verticalScrollBar().maximum() > 0
    assert area.horizontalScrollBarPolicy() == Qt.ScrollBarAlwaysOff
    before = panel.title_label.mapTo(panel, panel.title_label.rect().topLeft()).y()
    area.verticalScrollBar().setValue(area.verticalScrollBar().maximum())
    assert panel.title_label.mapTo(panel, panel.title_label.rect().topLeft()).y() == before
    assert panel.title_label.isVisible() and panel.chevron.isVisible()


def test_all_fields_still_round_trip(panel):
    s = ReportSettings(
        title="T",
        test_case_id="TC-1",
        tester="Ann",
        environment="Prod",
        description="d",
        header_text="H",
        footer_text="F",
        watermark_on=True,
        watermark_text="DRAFT",
        show_timestamps=False,
        page_numbers=False,
        include_env_info=False,
        cover_page=True,
        table_of_contents=True,
        steps_per_page=2,
    )
    panel.set_settings(s)
    assert panel.f_title.text() == "T" and panel.f_desc.toPlainText() == "d"
    assert panel.f_wm_on.isChecked() and panel.f_wm_text.text() == "DRAFT"
    assert not panel.f_ts.isChecked() and not panel.f_pn.isChecked() and not panel.f_env_info.isChecked()
    panel.f_tester.setText("Bob")
    panel.f_footer.setText("F2")
    panel.f_wm_on.setChecked(False)
    assert (s.tester, s.footer_text, s.watermark_on) == ("Bob", "F2", False)
    assert (s.title, s.test_case_id, s.steps_per_page, s.cover_page) == ("T", "TC-1", 2, True)


def test_image_quality_dropdown_lists_choices(panel):
    from snapdoc.export.image_quality import QUALITIES

    labels = [panel.f_quality.itemText(i) for i in range(panel.f_quality.count())]
    assert labels == [q.label for q in QUALITIES.values()]
    assert "Markdown and JSON keep the original" in panel.f_quality.toolTip()


def test_image_quality_loads_and_saves(panel):
    s = ReportSettings(image_quality="high")
    panel.set_settings(s)
    assert panel.f_quality.currentText() == "High"
    changed = []
    panel.changed.connect(lambda: changed.append(1))
    panel.f_quality.setCurrentIndex(panel.f_quality.findData("original"))
    assert s.image_quality == "original"
    assert changed == [1]
