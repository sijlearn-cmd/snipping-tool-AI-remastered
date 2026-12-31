# SnapDoc: test-evidence screen capture

Capture screenshots step by step while you walk through a flow, reorder and caption them, then export a clean **Word (.docx)** or **PDF** report with header, footer, page numbers and an optional watermark.

## How it works

```mermaid
flowchart LR
    A["Capture<br/>full screen, region,<br/>window or recorded clicks"] --> B["Edit steps<br/>caption, mark up,<br/>redact, reorder"]
    B --> C["Export report"]
    C --> D["Word / PDF / HTML"]
    C --> E["Markdown / JSON"]
    A -. saves automatically .-> S[("Session<br/>on your PC")]
    B -. saves automatically .-> S
```

## Features

- Full-screen (**F9**) and region (**F10**) capture, with global hotkeys that work while SnapDoc is minimized
- Sharp screenshots: lossless PNG at the screen's native resolution, correct on high-DPI and mixed-scaling multi-monitor setups
- Capture delay for menus and tooltips; choose which screen to capture
- Drag to reorder, caption each step, import existing images
- Mark up screenshots with **Highlight** and **Box**; marks stay editable and never change the original
- Word and PDF export: cover table (date, tester, environment), one step per page, header/footer, "Page X of Y", optional watermark
- **Report templates**: Letter or A4, portrait or landscape, compact margins, or your own (JSON in `Documents/SnapDoc/templates/`)
- Autosave after every change, with a backup copy; the last session reopens on launch
- Command-line report builder for automated test screenshots (Playwright etc.)

## Install on Windows (no Python needed)

1. Download **`SnapDoc-Setup-<version>.exe`** (from the Releases page, or from the latest
   *build-windows* run under **Actions → Artifacts**; artifacts arrive as a .zip, so unzip it first).
2. Double-click it. Windows may say **"Windows protected your PC"** because the installer isn't
   code-signed yet: click **More info → Run anyway**.
3. Click through the installer (no administrator rights needed). Start SnapDoc from the **Start menu**.
4. To remove it: **Settings → Apps → Installed apps → SnapDoc → Uninstall**.

Prefer no installer? Download **`SnapDoc-<version>-portable.zip`**, unzip it anywhere and run `SnapDoc.exe`.

**No Microsoft Word?** PDF reports open in any browser (Edge, Chrome). To open the Word (.docx) report,
use the free [LibreOffice](https://www.libreoffice.org/download/download/), or upload it to Google Docs
or Word for the web (free with a Microsoft account).

If something goes wrong, the details are in `Documents\SnapDoc\snapdoc.log`.

## Run from the repository (Windows)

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
| Highlight / box something | Click *Highlight* or *Box* above the preview, then drag over the area |
| Remove marks | *Clear marks* |
| Page size / layout | *Report settings → Template* |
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
ruff format --check .
ruff check .
mypy
pytest -q
```

Optional: `pre-commit install` runs the formatter and linter automatically on every commit.

On Linux without a screen, set `QT_QPA_PLATFORM=offscreen` (CI does this). GitHub Actions runs quick checks (lint, types, tests on Python 3.12) on pull requests, and everything (three Python versions, real OCR tests, a sample report as a docx + pdf artifact) on `main` and on the merge train's `integration/**` branches.

## Build the Windows app and installer

GitHub builds it automatically: every push to `main` or an `integration/**` branch runs
`.github/workflows/build-windows.yml` (for any other branch, use **Actions → build-windows → Run workflow**) on a Windows
machine, which builds the app, installs it silently, runs `SnapDoc.exe --self-test`, uninstalls it, and
uploads the installer and portable zip as artifacts. Pushing a tag such as `v0.3.0` also publishes a
GitHub Release with both files.

To build locally on a Windows PC, inside the activated `.venv`:

```bash
pip install -e ".[build]"
pyinstaller packaging/snapdoc.spec
dist\SnapDoc\SnapDoc.exe --self-test selftest-out
```

The app is created in `dist\SnapDoc\`. For the installer, install [Inno Setup 6](https://jrsoftware.org/isdl.php) and run
`iscc /DAppVersion=0.3.0 packaging\installer.iss` (output: `dist\SnapDoc-Setup-0.3.0.exe`).

## Reports from automated tests

Build the same report from a folder of images, with no GUI:

```bash
snapdoc-report path/to/screenshots --title "Checkout flow" --pdf --watermark DRAFT
snapdoc-report path/to/screenshots --format json   # also docx, pdf, html, md
```

(`python report_from_folder.py …` still works.) Files are ordered by name, and the name becomes the caption: `01_add_to_cart.png` → "add to cart".

## Platform notes

- **macOS:** allow *Screen Recording* (and *Accessibility*, for global hotkeys) for Terminal/Python in System Settings → Privacy & Security. SnapDoc tells you if the permission is missing.
- **Linux:** works on X11. Wayland blocks screen capture; SnapDoc shows how to switch to an Xorg session.
- If global hotkeys can't start, F9/F10 still work while the SnapDoc window is focused.
- A region selection stays within one monitor.

## Project layout

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how the code is organised, and recipes for adding buttons, markup tools, templates and export formats
- [CLAUDE.md](CLAUDE.md): file map for AI coding sessions
- [ROADMAP.md](ROADMAP.md): planned features · [CHANGELOG.md](CHANGELOG.md): what changed in each version
- [LEARNING.md](LEARNING.md): beginner explanations of how it all works
- [docs/tasks/](docs/tasks/README.md): roadmap split into one-session task cards · [docs/FEATURE_IDEAS.md](docs/FEATURE_IDEAS.md): competitor research
- [docs/USER_GUIDE.md](docs/USER_GUIDE.md): for testers · [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md): for beginners who want to change SnapDoc
- See a finished report without capturing anything: [samples/sample_report.pdf](samples/sample_report.pdf)

## License

SnapDoc is open source under the [MIT License](LICENSE). You are free to use, copy, modify and share it, as long as the license notice stays with it. SnapDoc depends on third-party libraries (for example PySide6, python-docx, ReportLab), which keep their own licenses.
