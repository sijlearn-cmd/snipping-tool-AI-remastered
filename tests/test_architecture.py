"""Guards the design rule: export, model, session, capture and geometry never import Qt."""

import subprocess
import sys
import warnings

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


# File size. Industry standard: Pylint's `too-many-lines` (C0302) warns above 1000 lines by default,
# so that is the hard limit here. Project guideline (NOT an industry standard): above 300 lines we
# only *warn*, as a nudge to split the file by job, because small files are cheaper for an AI agent to read.
MAX_LINES = 1000
SPLIT_HINT_LINES = 300


def _source_line_counts() -> dict[str, int]:
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "snapdoc"
    return {
        str(p.relative_to(src)): len(p.read_text(encoding="utf-8").splitlines()) for p in src.rglob("*.py")
    }


def test_no_source_file_is_too_big():
    too_big = {f: n for f, n in _source_line_counts().items() if n > MAX_LINES}
    assert not too_big, f"Split these files by job (>{MAX_LINES} lines, Pylint's default): {too_big}"


def test_large_files_get_a_split_hint():
    """Never fails: lists files over the project guideline in pytest's warnings summary."""
    for f, n in _source_line_counts().items():
        if n > SPLIT_HINT_LINES:
            warnings.warn(
                f"{f} has {n} lines (guideline {SPLIT_HINT_LINES}): consider splitting it by job",
                stacklevel=1,
            )
