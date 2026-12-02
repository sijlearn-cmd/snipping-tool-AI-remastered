"""Fold per-card note files (changes/*.md) into CHANGELOG.md and LEARNING.md, then delete them."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNRELEASED = "## [Unreleased]"


def parse_note(text: str) -> tuple[list[str], str]:
    """Return (changelog lines, learning text) from one note file."""
    sections: dict[str, list[str]] = {}
    current = ""
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip().lower()
            sections[current] = []
        elif current:
            sections[current].append(line)
    changelog = [x.rstrip() for x in sections.get("changelog", []) if x.strip()]
    learning = "\n".join(sections.get("learning", [])).strip()
    return changelog, learning


def add_changelog(text: str, lines: list[str]) -> str:
    """Put lines at the top of the Added list under [Unreleased] (created if missing)."""
    if not lines:
        return text
    block = "\n".join(lines) + "\n"
    if UNRELEASED not in text:
        head, sep, tail = text.partition("\n## ")
        return f"{head}\n{UNRELEASED}\n### Added\n{block}\n" + (sep + tail if sep else "")
    start = text.index(UNRELEASED)
    end = text.find("\n## ", start + 1)
    end = len(text) if end == -1 else end
    section = text[start:end]
    if "### Added\n" in section:
        section = section.replace("### Added\n", "### Added\n" + block, 1)
    else:
        section = section.replace(UNRELEASED + "\n", UNRELEASED + "\n### Added\n" + block + "\n", 1)
    return text[:start] + section + text[end:]


def add_learning(text: str, learnings: list[str]) -> str:
    """Append numbered sections before '## Principles followed' (or at the end)."""
    if not learnings:
        return text
    number = max((int(n) for n in re.findall(r"^## (\d+)\.", text, re.M)), default=0)
    parts = []
    for item in learnings:
        number += 1
        title, _, body = item.partition("\n")
        parts.append(f"## {number}. {title.strip()}\n{body.strip()}\n")
    block = "\n".join(parts) + "\n"
    marker = "## Principles followed"
    if marker in text:
        return text.replace(marker, block + marker, 1)
    return text.rstrip("\n") + "\n\n" + block


def fold(root: Path = ROOT) -> list[Path]:
    """Fold every note in root/changes (name order) and delete it. Returns the folded files."""
    notes = sorted(p for p in (root / "changes").glob("*.md") if p.name != "README.md")
    if not notes:
        return []
    lines: list[str] = []
    learnings: list[str] = []
    for note in notes:
        changelog, learning = parse_note(note.read_text(encoding="utf-8"))
        lines += changelog
        if learning:
            learnings.append(learning)
    for name, func, payload in (
        ("CHANGELOG.md", add_changelog, lines),
        ("LEARNING.md", add_learning, learnings),
    ):
        path = root / name
        path.write_text(func(path.read_text(encoding="utf-8"), payload), encoding="utf-8")
    for note in notes:
        note.unlink()
    return notes


def main() -> None:
    folded = fold()
    print(f"Folded {len(folded)} note file(s).")


if __name__ == "__main__":
    main()
