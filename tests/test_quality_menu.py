"""Export menu's Quality sub-menu (card 60)."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QMenu

from snapdoc.export.image_quality import QUALITIES
from snapdoc.gui.quality_menu import QualityMenu, format_size
from snapdoc.model import ReportSettings, Step


@pytest.fixture
def setup(qtbot, tmp_path):
    doc_settings = ReportSettings(image_quality="high")

    def set_quality(qid):
        doc_settings.image_quality = qid

    steps: list[Step] = []
    parent = QMenu()
    qtbot.addWidget(parent)
    qm = QualityMenu(parent, lambda: steps, lambda: doc_settings.image_quality, set_quality)
    return qm, doc_settings, steps, tmp_path


def _add_steps(steps, make_png, n=2):
    for i in range(n):
        steps.append(Step(image_path=make_png(f"s{i}.png", label=str(i))))


def test_submenu_has_four_exclusive_choices(setup):
    qm, _s, _steps, _ = setup
    qm.refresh()
    assert list(qm.actions) == list(QUALITIES)
    assert all(a.isCheckable() for a in qm.actions.values())
    assert [a.isChecked() for a in qm.actions.values()] == [qid == "high" for qid in QUALITIES]


def test_sets_quality_on_document(setup):
    qm, doc_settings, _steps, _ = setup
    qm.actions["compact"].trigger()
    assert doc_settings.image_quality == "compact"
    qm.refresh()
    assert qm.actions["compact"].isChecked() and not qm.actions["high"].isChecked()


def test_estimates_shown_when_steps_exist(setup, make_png):
    qm, _s, steps, _ = setup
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
