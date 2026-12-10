"""The first-run tips strip (card 90)."""

from __future__ import annotations

from pathlib import Path

import pytest
from PySide6.QtCore import QSettings

from snapdoc.gui import first_run
from snapdoc.gui.first_run import FirstRunTips
from test_architecture import find_hard_coded_colours


@pytest.fixture
def qs(tmp_path):
    return QSettings(str(tmp_path / "t.ini"), QSettings.Format.IniFormat)


def make(qtbot, qs):
    w = FirstRunTips(qs)
    qtbot.addWidget(w)
    w.show()
    return w


def test_shows_on_first_run(qtbot, qs):
    w = make(qtbot, qs)
    assert w.isVisible()
    assert len(w.tip_labels) == 3


def test_dismiss_persists(qtbot, qs):
    w = make(qtbot, qs)
    w.got_it.click()
    assert not w.isVisible()
    assert FirstRunTips(qs).isHidden()  # same settings = a restart


def test_tip_names_region_key(qtbot, qs):
    qs.setValue("hotkeys/region", "Ctrl+Shift+2")
    w = make(qtbot, qs)
    assert "Ctrl+Shift+2" in w.tip_labels[0].text()


def test_tokens_only():
    source = Path(first_run.__file__).read_text(encoding="utf-8")
    assert find_hard_coded_colours(source, "gui/first_run.py") == []
    assert "set_role" in source
