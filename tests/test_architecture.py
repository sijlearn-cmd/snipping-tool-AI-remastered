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


# Design tokens live only in gui/theme.py (ADR 0003, card 49).
COLOUR_ALLOW_LIST = {
    # file -> why a literal colour is allowed there
    "step_editor.py": "crop-frame black/white dashes must contrast with the screenshot, not the theme",
    "tools.py": "Style defaults are mark colours (screenshot data), equal to PALETTE[0] / HIGHLIGHT_PALETTE[0]",
}


def find_hard_coded_colours(source: str, filename: str) -> list[str]:
    """Messages for each string literal (not docstring) holding a `#abc` / `#aabbcc` colour."""
    import ast
    import re

    colour = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
    tree = ast.parse(source)
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docstrings.add(id(first.value))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            if colour.search(node.value):
                found.append(
                    f"{filename}:{node.lineno}: hard-coded colour {node.value!r}; use a theme token (gui/theme.py)"
                )
    return sorted(found)


def test_no_hard_coded_colours_in_gui():
    from pathlib import Path

    gui = Path(__file__).resolve().parents[1] / "src" / "snapdoc" / "gui"
    problems = []
    for path in sorted(gui.glob("*.py")):
        if path.name == "theme.py" or path.name in COLOUR_ALLOW_LIST:
            continue
        problems += find_hard_coded_colours(path.read_text(encoding="utf-8"), f"gui/{path.name}")
    assert not problems, "\n".join(problems)


def test_colour_guard_reports_file_and_line():
    src = '"""Doc with #fff is fine."""\n\nx = 1\ny = "border:1px solid #888"\n'
    assert find_hard_coded_colours(src, "gui/demo.py") == [
        "gui/demo.py:4: hard-coded colour 'border:1px solid #888'; use a theme token (gui/theme.py)"
    ]
    assert find_hard_coded_colours('x = "#aabbcc"  # comment #fff\ny = "no colour #12345g"', "f.py")[
        0
    ].startswith("f.py:1:")


def test_recording_indicator_uses_danger_role(qapp, tmp_path):
    from PySide6.QtCore import QSettings

    from snapdoc.gui import main_window as mw

    qs = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    w = mw.MainWindow(base_dir=tmp_path, qsettings=qs, global_hotkeys=False)
    ind = w.recorder_flow.indicator
    assert ind.property("role") == "danger"
    assert ind.styleSheet() == ""


def test_logo_warning_uses_danger_role(qapp, tmp_path):
    from PySide6.QtCore import QSettings

    from snapdoc.export import templates
    from snapdoc.gui.settings_panel import SettingsPanel

    p = SettingsPanel(
        templates.available(None), QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    )
    assert p.f_logo_warning.property("role") == "danger"
    assert p.f_logo_warning.styleSheet() == ""
