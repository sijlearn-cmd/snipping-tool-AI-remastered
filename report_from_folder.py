"""Kept for backwards compatibility: same as the `snapdoc-report` command.

    python report_from_folder.py path/to/screenshots --title "Checkout flow" --pdf
"""
import sys
from pathlib import Path

# Lets this script run from a plain checkout, even before `pip install -e .`
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from snapdoc.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
