# SnapDoc — test-evidence screen capture

Capture screenshots step by step while you walk through a flow, reorder and caption them, then export a clean **Word (.docx)** or **PDF** report with header, footer, page numbers and an optional watermark.

## Start it

You need **Python 3.10+** once: https://www.python.org/downloads/ (on Windows, tick **"Add python.exe to PATH"** during install).

- **Windows:** double-click `run_windows.bat`
- **macOS:** double-click `run_mac.command` (first time: right-click → Open, because it was downloaded)
- **Linux:** `./run_mac.command`

The first launch installs everything into a private `.venv` folder (about a minute). After that it opens straight away.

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

Your work saves automatically to `Documents/SnapDoc/sessions/`, and the last session reopens on launch. Screenshots are stored as lossless PNG at your screen's full resolution.

## Reports from automated tests

`report_from_folder.py` builds the same report from a folder of images, with no GUI, so you can use it after a Playwright run:

```
.venv/bin/python report_from_folder.py path/to/screenshots --title "Checkout flow" --pdf --watermark DRAFT
```

(On Windows use `.venv\Scripts\python`.) Files are ordered by name, and the name becomes the caption: `01_add_to_cart.png` → "add to cart".

## Platform notes

- **macOS:** grant *Screen Recording* (and *Accessibility*, for global hotkeys) to Terminal/Python in System Settings → Privacy & Security.
- **Linux:** works on X11. Wayland sessions block screen capture by design.
- If global hotkeys can't start, F9/F10 still work while the SnapDoc window is focused.
- Region capture across monitors with *different* scaling (e.g. 100% + 150%) may be slightly offset. Use *Full Screen* with a specific screen in that case.

## Files

- `app.py`: the GUI
- `capture.py`: screen grabbing
- `report.py`: Word/PDF export, reusable from your own scripts
- `report_from_folder.py`: command-line report builder
