"""Tests for scripts/fold_changes.py (per-card note files)."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "fold_changes.py"
spec = importlib.util.spec_from_file_location("fold_changes", SCRIPT)
assert spec and spec.loader
fold_changes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fold_changes)

CHANGELOG = "# Changelog\n\n## [Unreleased]\n### Added\n- old\n\n## [0.1]\n- x\n"
LEARNING = "# L\n\n## 1. One\ntext\n\n## Principles followed\n- p\n"


def make_repo(tmp_path: Path) -> Path:
    (tmp_path / "changes").mkdir()
    (tmp_path / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    (tmp_path / "LEARNING.md").write_text(LEARNING, encoding="utf-8")
    return tmp_path


def test_folds_two_notes_in_name_order_and_deletes_them(tmp_path: Path) -> None:
    root = make_repo(tmp_path)
    (root / "changes" / "02-b.md").write_text(
        "## Changelog\n- B\n\n## Learning\nTitle B\nbody b\n", encoding="utf-8"
    )
    (root / "changes" / "01-a.md").write_text(
        "## Changelog\n- A\n\n## Learning\nTitle A\nbody a\n", encoding="utf-8"
    )
    (root / "changes" / "README.md").write_text("keep me", encoding="utf-8")
    folded = fold_changes.fold(root)
    assert [p.name for p in folded] == ["01-a.md", "02-b.md"]
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    assert changelog.index("- A") < changelog.index("- B") < changelog.index("- old")
    learning = (root / "LEARNING.md").read_text(encoding="utf-8")
    assert "## 2. Title A" in learning and "## 3. Title B" in learning
    assert learning.index("## 3.") < learning.index("## Principles followed")
    assert not (root / "changes" / "01-a.md").exists()
    assert (root / "changes" / "README.md").exists()


def test_empty_folder_changes_nothing(tmp_path: Path) -> None:
    root = make_repo(tmp_path)
    assert fold_changes.fold(root) == []
    assert (root / "CHANGELOG.md").read_text(encoding="utf-8") == CHANGELOG
    assert (root / "LEARNING.md").read_text(encoding="utf-8") == LEARNING


def test_note_without_learning_leaves_learning_alone(tmp_path: Path) -> None:
    root = make_repo(tmp_path)
    (root / "changes" / "03-c.md").write_text("## Changelog\n- C\n", encoding="utf-8")
    fold_changes.fold(root)
    assert "- C" in (root / "CHANGELOG.md").read_text(encoding="utf-8")
    assert (root / "LEARNING.md").read_text(encoding="utf-8") == LEARNING


def test_creates_unreleased_when_missing() -> None:
    out = fold_changes.add_changelog("# Changelog\n\n## [0.1]\n- x\n", ["- N"])
    assert out.index("[Unreleased]") < out.index("- N") < out.index("[0.1]")
