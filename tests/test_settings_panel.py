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
