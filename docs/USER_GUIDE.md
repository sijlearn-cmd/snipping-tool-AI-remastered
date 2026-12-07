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
![What the SnapDoc window looks like](design/ui-revamp-light.png)
*What the window looks like (light theme).*

The bar across the top is grouped: **Region, Full screen, Window, Repeat, Record** and a
**capture options** menu, then **Import**, the **Export** button and a **⋯** menu at the right edge.
- **Full screen:** press **F9** or click *Full screen*.
- **Region:** press **F10** or click *Region*, then drag a box. **Esc** cancels.
- **Capture options menu:** holds the **delay** and the **screen** (or *All screens*). Its label reads
  "No delay" or "Delay N s". Use a delay (0-10 s) to capture menus or tooltips: press capture, then open the menu.
- **Record:** turns red and reads "Recording" while on; each click is captured.
- F9/F10 work even while SnapDoc is minimized; you'll hear a beep per capture.
- Every capture is saved as a lossless PNG at full resolution.
- **Theme:** under **⋯ > Theme** choose Light, Dark or System.

## Working with steps
Above the step list, the header reads "Steps · N" with small icon buttons: **Duplicate, Replace image,
Move up, Move down, Delete** and a menu with **Auto-fit all**. The same commands are in the right-click menu.
- **Caption:** select a step and type in the box under the preview (pre-filled from the window title).
- **Reorder:** drag in the list, or use *Move up* / *Move down*.
- **Delete:** select and press **Delete** (several at once with Ctrl/Shift-click).
- **Import images:** *Import* adds existing screenshots (e.g. from Playwright).
- **New / Open session:** under **⋯**.
- The coloured dot on a thumbnail shows the step's Pass / Fail / Blocked status.

## Marking up screenshots
Above the preview is one row of tools. Click one, or press its letter key.

| Tool | Key | What it does |
|---|---|---|
| Select | V | Pick, move or delete one mark |
| Box | R | Drag a box around a button or error |
| Ellipse | E | Drag to circle something |
| Line | L | Drag a line (Shift = straight) |
| Arrow | A | Drag an arrow (Shift = straight) |
| Highlight | H | Drag over text for a see-through block |
| Badge | N | Click to place numbered badges 1, 2, 3... |
| Text | T | Click, type a label, Enter to place it |
| Redact | O | Hide sensitive data |
| Crop | C | Drag over the part to keep |

- Press the same key again, or **Esc**, to put the tool down (dragging then pans). With Select and a mark
  selected, Esc only deselects it first.
- Letter keys work while the editor has focus, and not while you are typing in a caption, note or text label.
- **Colour:** click the colour circle to pick a colour for the tool you are using; it shows only that
  tool's colours plus your recent ones. Type a hex code like `1E88E5` and press Enter for an exact colour.
- **Width:** the width button opens Thin, Medium, Thick, Extra thick or Custom. The colour and width
  buttons hide for tools that do not use them.
- **Undo / Redo** are icons; **Clear marks** and **Reset crop** are in the **⋯** menu of the mark-up row.
- Status buttons read **✓ Pass, ✕ Fail, – Blocked**.

Marks are stored separately. Your original screenshot is never changed; marks are added only
in the preview and the exported report, so you can always remove them.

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
Tick *Show watermark* in the settings panel, and set the text
(default "DRAFT"). The preview shows it live; it appears on every page of the export.

## Export
**Export** is one blue button. Click it to export in the format you used last (Word the first time);
click its arrow to choose *Word*, *PDF*, *HTML*, *Markdown* or *JSON*. The format you export with becomes
the new default. Then choose where to save. The file opens when it's done. If saving fails, the file is
probably open in another program (Word, Acrobat...): close it and retry.
- **Word / PDF:** the evidence report to hand to a person.
- **HTML:** one web page you can email or open in a browser.
- **Markdown:** a `.md` file plus an `images/` folder, for wikis and Git.
- **JSON:** the same run as data, for scripts and test-management tools (not for reading). It
  comes with an `images/` folder next to it; keep the two together.

### Image quality (file size)
Word, PDF and HTML reports shrink the screenshots so the file stays small enough to email. Pick the
choice in **Report settings > Image quality**, or in the Export button's arrow menu under **Quality**
(it shows roughly how big the report will be). The same choice is used until you change it.

| Choice | What it does |
|---|---|
| Original | Every pixel, nothing changed. Biggest file. |
| High | Fits within 1600 x 2200 px, every colour. |
| Full size, compact | Full size, 256 colours. |
| Standard (recommended) | Fits within 1600 x 2200 px, 256 colours. Smallest file. |

The screenshots in your session are never changed, only the copies put in the report. Markdown and JSON
always keep the original screenshots.

## Sessions (save and open)
- Your work **saves automatically** after every change to `Documents/SnapDoc/sessions/<date_time>/`,
  with a backup copy (`session.json.bak`) that is used if the main file gets damaged.
- The last session reopens when you start SnapDoc.
- **⋯ > New session** starts fresh (the old one stays on disk). **⋯ > Open session** lets you pick
  a session folder to reopen.

## Keyboard shortcuts
| Key | Action |
|---|---|
| F9 | Capture full screen |
| F10 | Capture region (drag; Esc cancels) |
| Delete | Remove selected step(s) |
| V, R, E, L, A, H, N, T, O, C | Mark-up tools: Select, Box, Ellipse, Line, Arrow, Highlight, Badge, Text, Redact, Crop |
| Esc | Put the current tool down (or deselect a mark) |
| F11 / Shift+F10 / F8 | Window / repeat region / record mode *(coming soon)* |
| Ctrl+scroll, Ctrl+0, Ctrl+1 | Zoom, fit, 100% *(coming soon)* |
| Ctrl+Z / Ctrl+Y | Undo / redo annotations *(coming soon)* |
| Ctrl+C | Copy step image *(coming soon)* |

The tool letters work while the editor has focus, and not while you are typing in a caption, note or text label.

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
