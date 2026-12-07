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
