"""Guards the design rule: export, model, session, capture and geometry never import Qt."""

import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    "module",
    [
        "snapdoc.export",
        "snapdoc.model",
        "snapdoc.session",
        "snapdoc.capture",
        "snapdoc.geometry",
        "snapdoc.cli",
        "snapdoc.viewport",
    ],
)
def test_no_gui_imports(module):
    # A fresh Python process, so modules imported by other tests don't hide a problem.
    code = f"import sys, {module}; bad = [m for m in sys.modules if m.startswith('PySide6')]; print(bad)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]", f"{module} imports Qt: {out.stdout}"


MAX_LINES = 300  # keep files small so a change only needs to read one short file


def test_no_source_file_is_too_big():
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "snapdoc"
    too_big = {
        str(p.relative_to(src)): n
        for p in src.rglob("*.py")
        if (n := len(p.read_text(encoding="utf-8").splitlines())) > MAX_LINES
    }
    assert not too_big, f"Split these files (>{MAX_LINES} lines): {too_big}"
