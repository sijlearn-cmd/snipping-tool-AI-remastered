"""Build a report straight from a folder of screenshots -- no GUI needed.

Handy after an automated run, e.g. Playwright saving page.screenshot() files:

    python report_from_folder.py test-results/checkout --title "Checkout flow" --pdf --watermark DRAFT

Images are ordered by file name, and each file name becomes the step caption
(01_open_home.png -> "open home").
"""
import argparse
import re
from pathlib import Path

from report import ReportSettings, Step, export_docx, export_pdf


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--title", default="Test Evidence Report")
    ap.add_argument("--tester", default="")
    ap.add_argument("--environment", default="")
    ap.add_argument("--footer", default="")
    ap.add_argument("--watermark", default="", help="watermark text (omit for none)")
    ap.add_argument("--pdf", action="store_true", help="export PDF instead of Word")
    ap.add_argument("-o", "--output", help="output file path")
    a = ap.parse_args()

    folder = Path(a.folder)
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"})
    if not files:
        raise SystemExit(f"No images found in {folder}")
    steps = [Step(str(p), re.sub(r"^\d+[_\- ]*", "", p.stem).replace("_", " ").replace("-", " ")) for p in files]
    s = ReportSettings(title=a.title, tester=a.tester, environment=a.environment, footer_text=a.footer,
                       watermark_on=bool(a.watermark), watermark_text=a.watermark or "DRAFT")
    out = a.output or str(folder / (a.title.replace(" ", "_") + (".pdf" if a.pdf else ".docx")))
    (export_pdf if a.pdf else export_docx)(steps, s, out)
    print(f"Wrote {out} ({len(steps)} steps)")


if __name__ == "__main__":
    main()
