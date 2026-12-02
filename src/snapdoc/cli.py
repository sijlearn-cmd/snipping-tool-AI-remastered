"""Build a report straight from a folder of screenshots -- no GUI needed.

Handy after an automated run, e.g. Playwright saving page.screenshot() files:

    snapdoc-report test-results/checkout --title "Checkout flow" --pdf --watermark DRAFT
    snapdoc-report test-results/checkout --format json   (also: docx, pdf, html, md)

Images are ordered by file name, and each file name becomes the step caption
(01_open_home.png -> "open home").
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from snapdoc.export import EXPORTERS, export, templates
from snapdoc.model import ReportSettings, Step

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


def caption_from_filename(stem: str) -> str:
    """'01_add-to_cart' -> 'add to cart'."""
    return re.sub(r"^\d+[_\- ]*", "", stem).replace("_", " ").replace("-", " ").strip()


def steps_from_folder(folder: Path) -> list[Step]:
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
    return [Step(str(p), caption_from_filename(p.stem)) for p in files]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--title", default="Test Evidence Report")
    ap.add_argument("--tester", default="")
    ap.add_argument("--environment", default="")
    ap.add_argument("--footer", default="")
    ap.add_argument("--watermark", default="", help="watermark text (omit for none)")
    fmt = ap.add_mutually_exclusive_group()
    fmt.add_argument("--pdf", action="store_true", help="export PDF (shortcut for --format pdf)")
    fmt.add_argument(
        "--format",
        choices=sorted(EXPORTERS),
        help="output format (default: docx)",
    )
    ap.add_argument(
        "--template",
        default="standard",
        help=f"report template: {', '.join(templates.BUILTIN)} (or the id of a JSON in --templates-dir)",
    )
    ap.add_argument("--templates-dir", help="folder with your own *.json templates")
    ap.add_argument("-o", "--output", help="output file path")
    a = ap.parse_args(argv)

    folder = Path(a.folder)
    if not folder.is_dir():
        raise SystemExit(f"Not a folder: {folder}")
    steps = steps_from_folder(folder)
    if not steps:
        raise SystemExit(f"No images found in {folder}")
    s = ReportSettings(
        title=a.title,
        tester=a.tester,
        environment=a.environment,
        footer_text=a.footer,
        watermark_on=bool(a.watermark),
        watermark_text=a.watermark or "DRAFT",
    )
    kind = "pdf" if a.pdf else (a.format or "docx")
    out = a.output or str(folder / (a.title.replace(" ", "_") + "." + kind))
    s.template = a.template
    template = templates.get(a.template, Path(a.templates_dir) if a.templates_dir else None)
    export(kind, steps, s, out, template)
    print(f"Wrote {out} ({len(steps)} steps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
