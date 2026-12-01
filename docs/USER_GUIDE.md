# SnapDoc user guide (for testers)

SnapDoc helps you capture screenshots while you test, add captions, and turn them into
a Word or PDF evidence report. Want to see the result first? Open
[`samples/sample_report.pdf`](../samples/sample_report.pdf).

## Install and launch
1. Install **Python 3.10+** from https://www.python.org/downloads/
   (Windows: tick **"Add python.exe to PATH"**).
2. Start SnapDoc:
   - **Windows:** double-click `run_windows.bat`.
   - **macOS:** double-click `run_mac.command` (the first time: right-click → Open).
   - **Linux:** run `./run_mac.command` (X11 only; Wayland blocks screen capture).
3. The first start takes about a minute to install; after that it opens straight away.
4. **macOS:** allow *Screen Recording* and *Accessibility* for Terminal/Python in
   System Settings → Privacy & Security.

## Capturing
- **Full screen:** press **F9** or click *Full Screen*. Choose which screen with the
  *Screen* box (or *All screens*).
- **Region:** press **F10** or click *Region*, then drag a box. **Esc** cancels.
- **Delay:** set *Delay* (0–10 s) to capture menus or tooltips: press capture, then open the menu.
- F9/F10 work even while SnapDoc is minimized; you'll hear a beep per capture.
- Every capture is saved as a lossless PNG at full resolution.
- *(coming soon)* Active-window capture (F11), repeat last region (Shift+F10),
  record mode that captures on every click (F8) with a click marker.

## Working with steps
- **Caption:** select a step and type in the box under the preview.
  *(coming soon: caption pre-filled from the window title)*
- **Reorder:** drag in the list, or use ▲ Up / ▼ Down.
- **Delete:** select and press **Delete** (several at once with Ctrl/Shift-click).
- **Import images:** *Import Images…* adds existing screenshots (e.g. from Playwright).
- *(coming soon)* Zoom and pan the preview, Pass/Fail and expected vs actual per step,
  copy an image to the clipboard, crop.

## Annotations *(coming soon)*
Rectangle, ellipse, arrow, line, highlighter, numbered badges, text labels and
blur/redact, with a colour picker, recent colours, stroke width, select/move/delete and
undo/redo. Your original screenshot is never changed; markup is added only in the export.

## Report settings
On the right: **Title, Tester, Environment, Description, Header, Footer**, and checkboxes
for **Show capture time on each step** and **Page numbers in footer**.
The window title shows the report title and step count.
*(coming soon: environment details such as OS and screen size added automatically)*

## Watermark
Toggle *Watermark: ON/OFF* in the toolbar or tick *Show watermark*, and set the text
(default "DRAFT"). The preview shows it live; it appears on every page of the export.

## Export
Click *Export Word* or *Export PDF*, then choose where to save. The file opens when it's
done. If saving fails, the file is probably open in Word/Acrobat: close it and retry.
*(coming soon: HTML and Markdown export)*

## Sessions (save and open)
- Your work **saves automatically** to `Documents/SnapDoc/sessions/<date_time>/`.
- The last session reopens when you start SnapDoc.
- *New Session* starts fresh (the old one stays on disk). *Open Session…* lets you pick
  a session folder to reopen.

## Keyboard shortcuts
| Key | Action |
|---|---|
| F9 | Capture full screen |
| F10 | Capture region (drag; Esc cancels) |
| Delete | Remove selected step(s) |
| F11 / Shift+F10 / F8 | Window / repeat region / record mode *(coming soon)* |
| Ctrl+scroll, Ctrl+0, Ctrl+1 | Zoom, fit, 100% *(coming soon)* |
| Ctrl+Z / Ctrl+Y | Undo / redo annotations *(coming soon)* |
| Ctrl+C | Copy step image *(coming soon)* |

## FAQ
**F9/F10 don't work when SnapDoc is in the background.** Global hotkeys need
*Accessibility* permission on macOS; otherwise they only work while SnapDoc is focused.

**A region capture is slightly offset.** This happens with two monitors at different
scaling (e.g. 100% + 150%). Use *Full Screen* with a specific screen instead.

**Where are my screenshots?** In `Documents/SnapDoc/sessions/`, one folder per session.

**Can I build a report from automated test screenshots?** Yes:
`.venv/bin/python report_from_folder.py path/to/screenshots --title "Checkout" --pdf`
(Windows: `.venv\Scripts\python`). File names become captions.

**Linux shows a black screenshot.** You're on Wayland; log in with an X11 session.
