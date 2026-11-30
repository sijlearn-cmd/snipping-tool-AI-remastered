# SnapDoc: test-evidence screen capture

Capture screenshots step by step while you walk through a flow, reorder and caption them, then export a clean **Word (.docx)** or **PDF** report with header, footer, page numbers and an optional watermark.

## Features

- Full-screen (**F9**) and region (**F10**) capture, with global hotkeys that work while SnapDoc is minimized
- Sharp screenshots: lossless PNG at the screen's native resolution, correct on high-DPI and mixed-scaling multi-monitor setups
- Capture delay for menus and tooltips; choose which screen to capture
- Drag to reorder, caption each step, import existing images
- Word and PDF export: cover table (date, tester, environment), one step per page, header/footer, "Page X of Y", optional watermark
- Autosave after every change, with a backup copy; the last session reopens on launch
- Command-line report builder for automated test screenshots (Playwright etc.)

## Windows setup (easiest)

1. Install **Python 3.11 or newer** from https://www.python.org/downloads/ and tick **"Add python.exe to PATH"** during install.
2. Download this repository (green **Code** button → *Download ZIP*) and unzip it, or `git clone` it.
3. Double-click **`run_windows.bat`**. The first launch installs everything into a private `.venv` folder (about a minute); after that it opens straight away.

macOS: double-click `run_mac.command` (first time: right-click → Open). Linux (X11): `./run_mac.command`.

## Use it

| Action | How |
|---|---|
| Capture whole screen | **F9** or *Full Screen* |
| Capture a region | **F10** or *Region*, then drag (Esc cancels) |
| Capture a menu or tooltip | Set *Delay* to 3 s, press capture, open the menu |
| Caption a step | Select it, type in the box under the preview |
| Reorder | Drag in the list, or ▲ / ▼ |
| Remove | Select, press **Delete** |
| Watermark | *Watermark: ON/OFF* button (the preview shows it live) |
| Add existing screenshots | *Import Images…* |
| Export | *Export Word* / *Export PDF* |

**Tip for long test runs:** minimize SnapDoc and keep pressing **F9 / F10**. The window stays out of the way and you'll hear a beep for each capture.

Sessions are saved in `Documents/SnapDoc/sessions/`.

## Run from source (developers)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -e ".[dev]"
snapdoc                          # or: python -m snapdoc
```

## Run the tests

```bash
ruff check .
pytest -q
```

On Linux without a screen, set `QT_QPA_PLATFORM=offscreen` (CI does this). GitHub Actions runs lint and tests on every push and pull request and uploads a sample report (docx + pdf) as a downloadable artifact.

## Build a Windows .exe

On a Windows PC, inside the activated `.venv`:

```bash
pip install -e ".[build]"
pyinstaller packaging/snapdoc.spec
```

The app is created in `dist\SnapDoc\`. Start `dist\SnapDoc\SnapDoc.exe`, or zip the whole `dist\SnapDoc` folder to give it to colleagues (they don't need Python).

## Reports from automated tests

Build the same report from a folder of images, with no GUI:

```bash
snapdoc-report path/to/screenshots --title "Checkout flow" --pdf --watermark DRAFT
```

(`python report_from_folder.py …` still works.) Files are ordered by name, and the name becomes the caption: `01_add_to_cart.png` → "add to cart".

## Platform notes

- **macOS:** allow *Screen Recording* (and *Accessibility*, for global hotkeys) for Terminal/Python in System Settings → Privacy & Security. SnapDoc tells you if the permission is missing.
- **Linux:** works on X11. Wayland blocks screen capture; SnapDoc shows how to switch to an Xorg session.
- If global hotkeys can't start, F9/F10 still work while the SnapDoc window is focused.
- A region selection stays within one monitor.

## Project layout

See [CLAUDE.md](CLAUDE.md) for a map of the code, [ROADMAP.md](ROADMAP.md) for planned features, and [LEARNING.md](LEARNING.md) for beginner explanations of how it all works.
