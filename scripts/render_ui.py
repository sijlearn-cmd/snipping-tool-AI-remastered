"""Render the real SnapDoc window to PNGs, in both themes, for UI pull requests.

    QT_QPA_PLATFORM=offscreen python scripts/render_ui.py out/ [--scale 2]

Writes main-, settings-collapsed- and colour-popover-<light|dark>.png (1280 x 800 window).
Not written: export-menu-<theme>.png, because the Export split-button menu is a native popup
that cannot be grabbed offscreen. Uses a temporary folder and temporary QSettings, no hotkeys,
and generated images only (no real screenshots, no personal data).
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from snapdoc.gui import main_window as mw

CAPTIONS = [
    "Open the login page",
    "Enter a valid user name and password, then press Sign in and wait for the dashboard to finish loading all widgets",
    "Open the reports menu",
    "Export the monthly report",
    "Check the downloaded file",
]
STATUS = {1: "pass", 3: "fail"}


def sample_image(n: int) -> Image.Image:
    """A generated fake screen: title bar, sidebar and a few blocks. No real content."""
    img = Image.new("RGB", (1600, 900), (236, 240, 245))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1600, 60), fill=(50 + n * 20, 90, 160))
    d.rectangle((0, 60, 260, 900), fill=(220, 226, 235))
    for i in range(4):
        d.rectangle((320 + i * 300, 160, 560 + i * 300, 360), fill=(255, 255, 255), outline=(180, 190, 205))
    d.text((24, 22), f"Sample step {n + 1}", fill=(255, 255, 255))
    return img


def _set_theme(win: mw.MainWindow, theme: str) -> None:
    win._set_theme(theme)  # private on purpose: the script depends on it (one place only)


def _open_popover(win: mw.MainWindow) -> None:
    win.editor.markup_bar.tool_buttons["box"].setChecked(True)
    win.editor.colour_bar._open_popover()  # private on purpose, like _set_theme above


def _grab(widget, path: Path, scale: int) -> None:
    pix = widget.grab()
    if scale != 1:
        pix = pix.scaled(pix.width() * scale, pix.height() * scale)
    pix.save(str(path), "PNG")


def render(out: Path, scale: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        qs = QSettings(str(Path(tmp) / "settings.ini"), QSettings.IniFormat)
        win = mw.MainWindow(base_dir=Path(tmp), qsettings=qs, global_hotkeys=False)
        win.setFixedSize(
            1280, 800
        )  # fixed, so a wider minimum size (font differences) cannot change the picture size
        win.show()
        for n, cap in enumerate(CAPTIONS):
            win.add_image(sample_image(n), cap)
            if n in STATUS:
                win.doc.set_status(win.doc.steps[n].id, STATUS[n])
        win.step_flow.refresh(win.doc.steps[1].id)
        for theme in ("light", "dark"):
            _set_theme(win, theme)
            win.settings_panel.set_collapsed(False, save=False)
            _grab(win, out / f"main-{theme}.png", scale)
            win.settings_panel.set_collapsed(True, save=False)
            _grab(win, out / f"settings-collapsed-{theme}.png", scale)
            win.settings_panel.set_collapsed(False, save=False)
            _open_popover(win)
            _grab(win.editor.colour_bar.popover, out / f"colour-popover-{theme}.png", scale)
            win.editor.colour_bar.popover.close()
        win.close()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=Path, help="folder for the PNGs (created if missing)")
    p.add_argument(
        "--scale", type=int, default=1, choices=(1, 2), help="device scale (2 for pictures to look at)"
    )
    args = p.parse_args(argv)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    try:
        render(args.out, args.scale)
    except Exception as e:  # one-line message, non-zero exit
        print(f"render_ui failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    del app
    return 0


if __name__ == "__main__":
    sys.exit(main())
