"""scripts/render_ui.py writes pictures of the real window (card 57)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtCore import QSettings

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "render_ui.py"
NAMES = [f"{n}-{t}.png" for t in ("light", "dark") for n in ("main", "settings-collapsed", "colour-popover")]


@pytest.fixture(scope="module")
def render_ui():
    spec = importlib.util.spec_from_file_location("render_ui", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["render_ui"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_writes_all_pngs_for_both_themes(render_ui, tmp_path):
    out = tmp_path / "new" / "out"  # does not exist yet: the script creates it
    assert render_ui.main([str(out)]) == 0
    for name in NAMES:
        assert Image.open(out / name).size == (1280, 800) or name.startswith("colour-popover")
    assert Image.open(out / "colour-popover-light.png").width > 50


def test_scale_two_doubles_size(render_ui, tmp_path):
    assert render_ui.main([str(tmp_path), "--scale", "2"]) == 0
    assert Image.open(tmp_path / "main-dark.png").size == (2560, 1600)


def test_does_not_touch_real_settings(render_ui, tmp_path, monkeypatch):
    seen = []
    real = QSettings

    class Spy(real):
        def __init__(self, *args):
            seen.append(args)
            super().__init__(*args)

    monkeypatch.setattr(render_ui, "QSettings", Spy)
    assert render_ui.main([str(tmp_path)]) == 0
    assert seen and all(str(a[0]).endswith(".ini") for a in seen)


def test_run_error_exits_non_zero(render_ui, tmp_path, capsys):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    assert render_ui.main([str(blocker / "sub")]) == 1
    assert capsys.readouterr().err.count("\n") == 1
