# SnapDoc user guide (for testers)

SnapDoc helps you capture screenshots while you test, add captions, and turn them into
a Word or PDF evidence report. Want to see the result first? Open
[`samples/sample_report.pdf`](../samples/sample_report.pdf).

## Install and launch
**Windows (recommended): the installer, no Python needed.**
1. Download `SnapDoc-Setup-<version>.exe` (Releases page, or *Actions → build-windows → Artifacts*,
   which arrives as a .zip; unzip it first).
2. Double-click it. If Windows says **"Windows protected your PC"**, click **More info → Run anyway**
   (the installer isn't code-signed yet).
3. Start SnapDoc from the **Start menu**. Uninstall via *Settings → Apps → Installed apps*.
4. No installer wanted? Unzip `SnapDoc-<version>-portable.zip` and run `SnapDoc.exe`.

**From the repository (any OS):** install Python 3.11+ (Windows: tick **"Add python.exe to PATH"**),
then double-click `run_windows.bat` (Windows) or `run_mac.command` (macOS; first time right-click → Open).
Linux (X11 only): `./run_mac.command`. The first start takes about a minute.

**macOS:** allow *Screen Recording* and *Accessibility* in System Settings → Privacy & Security.
SnapDoc tells you if the permission is missing.

**No Microsoft Word?** PDF reports open in any browser. Open .docx reports with LibreOffice, Google Docs or Word for the web.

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

## Marking up screenshots
Above the preview:
- **Highlight**: drag over text for a see-through yellow block.
- **Box**: drag to draw a red box around a button or error.
- **Clear marks**: removes all marks from the selected step.

Marks are stored separately. Your original screenshot is never changed; marks are added only
in the preview and the exported report, so you can always remove them.

*(coming soon)* Ellipse, arrow, line, numbered badges, text labels, blur/redact, colour picker
with recent colours, stroke width, select/move/delete one mark, and undo/redo.

## Report settings
On the right: **Title, Tester, Environment, Description, Header, Footer**, checkboxes
for **Show capture time on each step** and **Page numbers in footer**, and **Template**.
Template choices: Letter or A4, portrait or landscape, compact margins. You can add your own
as a JSON file in `Documents/SnapDoc/templates/`; it appears in the list on the next start.
The window title shows the report title and step count.
*(coming soon: environment details such as OS and screen size added automatically)*

## Report layout and logo
Under **Template** in the settings: tick **Cover page** (title page first) and **Table of
contents**, set **Screenshots per page** to 1 or 2, and press **Logo → Choose…** to pick a PNG or
JPEG (**Clear** removes it). An unreadable file shows a red note and is not used. The logo belongs
to this report only; for a team logo add `"logo": "acme.png"` to a template JSON in
`Documents/SnapDoc/templates/` (a relative path is read from that folder).

## Watermark
Toggle *Watermark: ON/OFF* in the toolbar or tick *Show watermark*, and set the text
(default "DRAFT"). The preview shows it live; it appears on every page of the export.

## Export
Click a format button (*Word*, *PDF*, *HTML*, *Markdown* or *JSON*), then choose where to save.
The file opens when it's done. If saving fails, the file is probably open in another program
(Word, Acrobat…): close it and retry.
- **Word / PDF:** the evidence report to hand to a person.
- **HTML:** one web page you can email or open in a browser.
- **Markdown:** a `.md` file plus an `images/` folder, for wikis and Git.
- **JSON:** the same run as data, for scripts and test-management tools (not for reading). It
  comes with an `images/` folder next to it; keep the two together.

## Sessions (save and open)
- Your work **saves automatically** after every change to `Documents/SnapDoc/sessions/<date_time>/`,
  with a backup copy (`session.json.bak`) that is used if the main file gets damaged.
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

**Where are my screenshots?** In `Documents/SnapDoc/sessions/`, one folder per session.

**Can I build a report from automated test screenshots?** Yes, from the repository:
`snapdoc-report path/to/screenshots --title "Checkout" --pdf` (or `python report_from_folder.py …`).
File names become captions.

**Something went wrong. Where is the log?** `Documents/SnapDoc/snapdoc.log`.

**Region capture across two monitors?** A region stays within one screen; capture each screen separately.

**Linux shows a black screenshot.** You're on Wayland; log in with an X11 session.
