"""Markdown export: a .md file plus an images/ folder next to it.

Markdown is plain text that GitHub, GitLab, Jira and most wikis show as a formatted
page. Images can't live inside a .md file, so each step's screenshot is saved as
images/step_01.png, ... and linked with a relative path: `![Step 1](images/step_01.png)`.
Upload or commit the .md together with its images/ folder.
"""

from __future__ import annotations

import re
import shutil
from html import escape
from pathlib import Path

from snapdoc.export.common import (
    DEFAULT_TITLE,
    info_rows,
    prepared_images,
    step_heading,
    step_notes,
    step_status,
)
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings, Step

IMAGES_DIR = "images"


def md_text(text: str) -> str:
    """Make user text safe to print in Markdown.

    `<`, `>` and `&` become HTML entities (so `<script>` is shown, never run) and
    Markdown symbols get a backslash (so `*bold*` or `[link]` stays literal text).
    """
    text = escape(text, quote=False)
    text = re.sub(r"([\\`*_\[\]|#])", r"\\\1", text)
    return " ".join(text.split())  # one line: a newline would break a heading or table cell


def _note_line(line: str) -> str:
    """`md_text` for a line that gets its own paragraph, such as a line of a pasted log.

    At the start of a line `-`, `+`, `=` or `1.` would make a list or a rule, and `~~~` a
    code block, so those get a backslash too. `md_text` has already removed indentation.
    """
    text = md_text(line).replace("~", r"\~")
    text = re.sub(r"^([-+=])", r"\\\1", text)
    return re.sub(r"^(\d+)([.)])(?= |$)", r"\1\\\2", text)


def _result_lines(step: Step) -> list[str]:
    """The step's result and notes; empty when the tester filled in none.

    Each line of a note is its own paragraph (a blank line after it), because Markdown
    joins neighbouring lines into one.
    """
    lines = []
    status = step_status(step)
    if status:
        lines += [f"**{status.upper()}**", ""]
    for label, text in step_notes(step):
        first, *rest = [_note_line(line) for line in text.splitlines() if line.strip()]
        lines += [f"**{label}:** {first}", ""]
        for line in rest:
            lines += [line, ""]
    return lines


def export_markdown(
    steps: list[Step], settings: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write the .md file and its images/ folder. Returns out_path.

    `template` is accepted so every exporter has the same signature; Markdown has no page
    layout or colours, so it isn't used.
    """
    s = settings
    out = Path(out_path)
    img_dir = out.parent / IMAGES_DIR
    img_dir.mkdir(parents=True, exist_ok=True)
    for old in img_dir.glob("step_*.png"):  # drop screenshots from an earlier, longer export
        old.unlink()

    lines: list[str] = []
    if s.header_text:
        lines += [f"_{md_text(s.header_text)}_", ""]
    lines += [f"# {md_text(s.title or DEFAULT_TITLE)}", ""]
    if s.watermark_on and s.watermark_text.strip():
        lines += [f"> **{md_text(s.watermark_text.strip())}**", ""]
    lines += ["| | |", "|---|---|"]
    lines += [f"| **{md_text(k)}** | {md_text(v)} |" for k, v in info_rows(s, steps)]
    lines.append("")
    if s.description:
        lines += [md_text(p) for p in s.description.splitlines() if p.strip()]
        lines.append("")
    with prepared_images(steps) as images:
        for i, (step, img) in enumerate(zip(steps, images, strict=True), 1):
            name = f"step_{i:02d}.png"
            shutil.copyfile(img, img_dir / name)
            lines += [f"## {md_text(step_heading(i, step))}", ""]
            lines += _result_lines(step)
            if s.show_timestamps and step.captured_at:
                lines += [f"_Captured {md_text(step.captured_at)}_", ""]
            lines += [f"![Step {i}]({IMAGES_DIR}/{name})", ""]
    if s.footer_text:
        lines += ["---", "", f"_{md_text(s.footer_text)}_", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    return out_path
