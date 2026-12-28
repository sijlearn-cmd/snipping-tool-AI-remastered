"""HTML export: one self-contained .html file that opens offline in any browser.

Screenshots are embedded as base64 "data URIs" (the image bytes written inside the
page as text), so the single file can be emailed or attached without an images folder.
Every piece of user text goes through `html.escape`, so a caption like `<script>` shows
as text instead of running.
"""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from PIL import Image

from snapdoc.export.common import (
    DEFAULT_TITLE,
    info_rows,
    logo_file,
    prepared_images,
    resolve_template,
    status_color,
    step_heading,
    step_notes,
    step_status,
)
from snapdoc.export.templates import ReportTemplate
from snapdoc.model import ReportSettings, Step

_CSS = """
body {{ font-family: {font}, Arial, sans-serif; margin: 0; background: #f4f5f7; color: #222; }}
main {{ max-width: 960px; margin: 0 auto; padding: 24px; background: #fff; }}
h1, h2 {{ color: {accent}; }}
.meta {{ color: {muted}; font-size: 0.9em; }}
table {{ border-collapse: collapse; margin: 12px 0; }}
th, td {{ border: 1px solid {border}; padding: 6px 10px; text-align: left; }}
th {{ background: {fill}; }}
section.step {{ margin-top: 32px; border-top: 1px solid {border}; padding-top: 8px; }}
section.step img {{ max-width: 100%; height: auto; border: 1px solid {border}; }}
img.logo {{ height: {logo_h}in; width: auto; display: block; margin-bottom: 8px; }}
nav.contents ol {{ padding-left: 1.4em; }}
header, footer {{ color: {muted}; font-size: 0.85em; padding: 6px 0; }}
.watermark {{ position: fixed; inset: 0; display: flex; align-items: center; justify-content: center;
  pointer-events: none; font-size: 120px; font-weight: bold; color: rgba(128,128,128,0.12);
  transform: rotate(-30deg); z-index: 10; }}
"""


def _img_tag(path: str, alt: str) -> str:
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    return f'<img src="data:image/png;base64,{data}" alt="{escape(alt)}">'


def _logo_tag(path: Path, height_in: float) -> str:
    """The logo as an embedded <img>, with the MIME type read from the file itself."""
    with Image.open(path) as img:
        mime = Image.MIME.get(img.format or "", "image/png")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f'<img class="logo" src="data:{mime};base64,{data}" alt="Logo" style="height:{height_in}in">'


def _result_tags(step: Step, t: ReportTemplate) -> list[str]:
    """The step's result and notes; empty when the tester filled in none."""
    tags = []
    status = step_status(step)
    if status:  # the word as well as the colour, for readers who can't tell colours apart
        tags.append(f'<p><strong style="color:{status_color(t, status)}">{status.upper()}</strong></p>')
    for label, text in step_notes(step):
        lines = "<br>".join(escape(line) for line in text.splitlines())
        tags.append(f"<p><strong>{label}:</strong> {lines}</p>")
    return tags


def export_html(
    steps: list[Step], settings: ReportSettings, out_path: str, template: ReportTemplate | None = None
) -> str:
    """Write one .html file with all images embedded. Returns out_path."""
    s = settings
    t = resolve_template(s, template)
    title = s.title or DEFAULT_TITLE
    css = _CSS.format(
        font=t.font_docx,
        accent=t.accent,
        muted=t.muted,
        border=t.table_border,
        fill=t.table_fill,
        logo_h=t.logo_height_in,
    )
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{escape(title)}</title><style>{css}</style></head><body>",
    ]
    if s.watermark_on and s.watermark_text.strip():
        parts.append(f'<div class="watermark" aria-hidden="true">{escape(s.watermark_text.strip())}</div>')
    parts.append("<main>")
    logo = logo_file(s, t)
    if logo is not None:
        parts.append(_logo_tag(logo, t.logo_height_in))
    if s.header_text:
        parts.append(f"<header>{escape(s.header_text)}</header>")
    parts.append(f"<h1>{escape(title)}</h1><table>")
    parts += [f"<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>" for k, v in info_rows(s, steps)]
    parts.append("</table>")
    if s.description:
        parts.append(f"<p>{escape(s.description).replace(chr(10), '<br>')}</p>")
    if s.table_of_contents and steps:
        items = "".join(
            f'<li><a href="#step-{i}">{escape(step_heading(i, st))}</a></li>' for i, st in enumerate(steps, 1)
        )
        parts.append(f'<nav class="contents"><h2>Contents</h2><ol>{items}</ol></nav>')
    with prepared_images(steps, s.image_quality) as images:
        for i, (step, img) in enumerate(zip(steps, images, strict=True), 1):
            heading = step_heading(i, step)
            parts.append(f'<section class="step" id="step-{i}"><h2>{escape(heading)}</h2>')
            parts += _result_tags(step, t)
            if s.show_timestamps and step.captured_at:
                parts.append(f'<p class="meta">Captured {escape(step.captured_at)}</p>')
            parts.append(_img_tag(img, heading) + "</section>")
    if s.footer_text:
        parts.append(f"<footer>{escape(s.footer_text)}</footer>")
    parts.append("</main></body></html>")
    Path(out_path).write_text("\n".join(parts), encoding="utf-8")
    return out_path
