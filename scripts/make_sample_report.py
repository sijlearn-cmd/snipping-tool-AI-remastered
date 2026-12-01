"""Generate a sample report (docx + pdf) from fake screenshots.

Used by CI (uploaded as a build artifact) and to eyeball layout changes:

    python scripts/make_sample_report.py [output_folder]
"""

import sys

from snapdoc.selftest import run

if __name__ == "__main__":
    for p in run(sys.argv[1] if len(sys.argv) > 1 else "sample-report"):
        print(f"Wrote {p}")
