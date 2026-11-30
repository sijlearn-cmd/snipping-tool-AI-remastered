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
    ],
)
def test_no_gui_imports(module):
    # A fresh Python process, so modules imported by other tests don't hide a problem.
    code = f"import sys, {module}; bad = [m for m in sys.modules if m.startswith('PySide6')]; print(bad)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]", f"{module} imports Qt: {out.stdout}"
