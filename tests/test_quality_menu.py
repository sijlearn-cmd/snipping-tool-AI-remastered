"""Export menu's Quality sub-menu (card 60)."""

from __future__ import annotations

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMenu

from snapdoc.export import templates
from snapdoc.export.image_quality import QUALITIES
from snapdoc.gui.quality_menu import QualityMenu, format_size
from snapdoc.gui.settings_panel import SettingsPanel
from snapdoc.model import ReportSettings, Step


@pytest.fixture
def setup(qtbot, tmp_path):
    panel = SettingsPanel(templates.available(None), QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat))
    qtbot.addWidget(panel)
    panel.set_settings(ReportSettings(image_quality="high"))
    steps: list[Step] = []
    parent = QMenu()
    qtbot.addWidget(parent)
    qm = QualityMenu(parent, lambda: steps, panel)
    return qm, panel, steps, tmp_path


def _add_steps(steps, make_png, n=2):
    for i in range(n):
        steps.append(Step(image_path=make_png(f"s{i}.png", label=str(i))))


def test_submenu_has_four_exclusive_choices(setup):
    qm, _panel, _steps, _ = setup
    qm.refresh()
    assert list(qm.actions) == list(QUALITIES)
    assert all(a.isCheckable() for a in qm.actions.values())
    assert [a.isChecked() for a in qm.actions.values()] == [qid == "high" for qid in QUALITIES]


def test_pick_updates_settings_and_panel(setup):
    qm, panel, _steps, _ = setup
    qm.actions["compact"].trigger()
    assert panel.settings.image_quality == "compact"
    assert panel.f_quality.currentData() == "compact"
    qm.refresh()
    assert qm.actions["compact"].isChecked() and not qm.actions["high"].isChecked()


def test_estimates_shown_when_steps_exist(setup, make_png):
    qm, _panel, steps, _ = setup
    _add_steps(steps, make_png)
    qm.refresh()
    assert "≈" in qm.actions["standard"].text()
    assert qm.actions["standard"].text().startswith("Standard (recommended)")
    assert "≈" in qm.actions["original"].text()


def test_no_sizes_without_steps(setup):
    qm, *_ = setup
    qm.refresh()
    assert all("≈" not in a.text() for a in qm.actions.values())


def test_format_size():
    assert format_size(2_500_000) == "≈ 2.5 MB"
    assert format_size(800_000) == "≈ 800 KB"
    assert format_size(10) == "≈ 1 KB"
