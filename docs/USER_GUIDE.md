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

The bar across the top, from left to right, has **New capture**, **Record clicks** and **Import**. At the
right edge are **Export report** and the **⋯** menu.
- **New capture:** click it to capture in the mode you used last (Region the first time). Its arrow opens a
  menu with **Region**, **Window** (Windows), **Full screen**, **Repeat last region**, the **delay** and the **screen**.
- **Keys:** **F10** Region, **F9** Full screen, **F11** Window (Windows), **Shift+F10** Repeat last region.
  Region: drag a box; **Esc** cancels. Repeat last region captures the same box as your last region, with no drag.
  It stays greyed out until you have captured a region once.
- The keys above are the default. You can change them (see *Shortcuts* below).
- **Delay and screen:** the delay (0-10 s) waits before the capture, so you can open a menu or tooltip: press
  capture, then open the menu. The screen chooses which screen *Full screen* captures (or *All screens*).
- **Record clicks:** turns red and reads "Recording" while on. Press **F8** to start or stop it. Each click
  becomes a step, captioned from the control you clicked (see *Smart captions*).
- F9/F10 work even while SnapDoc is minimized; you'll hear a beep per capture.
- Every capture is saved as a lossless PNG at full resolution.
- **Theme:** under **⋯ > Theme** choose Light, Dark, **Navy and sky** or System. *Navy and sky* is a light theme in navy and blue; its Export button is blue with white
  text. SnapDoc remembers your choice. On Windows 11 the window shows the soft
  Mica background; on other systems it looks the same as before.

### The three panels
- **Steps list** (left): each step's thumbnail, number and caption, with **✓ Pass**, **✕ Fail** and **–** (Blocked)
  buttons on every row.
- **Screenshot** (middle): the open step's picture, with the mark-up tools above it.
- **Step details** (right): the open step's **Caption**, its **Result** (✓ Pass, ✕ Fail, – Blocked), the
  **Expected result** and **Actual result** boxes, then the **Report** fields (Test case ID, Tester, Environment)
  with an **Edit report details…** link. Drag the divider to resize it; SnapDoc remembers the width.

### Quick card after a capture
After each capture a small card pops up in the bottom-right corner of the screen you are on. It shows
the thumbnail, a caption box and four buttons:
- **✓ Pass** and **✕ Fail** set the result and close the card.
- **Enter** in the caption box saves the caption and closes the card (no result is set).
- **Mark up** brings SnapDoc forward on that step, so you can draw on it.
- **Undo capture** deletes that step.

The card never takes focus, so you can keep testing. It fades after 6 seconds, unless the pointer is over
it or you are typing in the caption box. On Windows, the app you were testing comes back to the front after
Pass, Fail, Enter or Undo. The card is on by default; turn it off under **⋯ > Show quick card after capture**.

### Mini mode
**⋯ > Mini mode** folds SnapDoc into a slim bar that floats on top of your other windows. It has
**Region**, **Window**, **Full**, **Record**, a **Steps** count, **Export**, and **⤢** to bring the full window
back. Drag the bar by its grip (⋮⋮); SnapDoc remembers where you left it.

### First-run tips
Until you click **Got it** (on the right), a thin strip above the mark-up row shows three tips: capture with your region key,
caption the step, and export. After that click it stays hidden, for every session.

## Working with steps
Above the step list, the header reads "Steps · N" with small icon buttons: **Duplicate, Replace image,
Move up, Move down, Delete** and a menu with **Auto-fit all**. The same commands are in the right-click menu.
- **Preview size:** **Fit** shows a screenshot that already fits the window at 100 %, so small
  screenshots stay sharp; only big ones shrink. Use **+** or the mouse wheel to zoom in.
- **Caption:** select a step and type in the **Caption** box in the details panel on the right. SnapDoc may
  fill it in from the control you clicked (see *Smart captions*).
- **Reorder:** drag in the list, or use *Move up* / *Move down*.
- **Delete:** select and press **Delete** (several at once with Ctrl/Shift-click).
- **Import images:** *Import* adds existing screenshots (e.g. from Playwright).
- **New / Open session:** under **⋯**.
- **Result buttons:** each row has **✓ Pass**, **✕ Fail** and **–** (Blocked) buttons. Click one to set the result;
  click the lit one again to clear it. With the steps list selected, press **P** (Pass), **F** (Fail),
  **B** (Blocked) or **0** (clear).
- Each step's result also shows as a coloured dot and a coloured bar on the left edge of its row in the list
  (green Pass, red Fail, amber Blocked). Rows with no result have neither.
- **Result in the details panel:** the panel on the right shows "Step 2 of 5" and three chips set the result:
  **✓ Pass**, **✕ Fail**, **– Blocked**. Press **Ctrl+Shift+P** for Pass and **Ctrl+Shift+F** for Fail; click a
  lit chip again to clear it. The caption box grows to three lines; press Enter to finish.

## Smart captions
When you capture a click or a key press, SnapDoc can write the step's caption from the control you used, so you
do not have to type it. A click on a button gives a caption like **Click “Add to Cart”**. A drop-down gives
**Open the “Size” drop-down**.

- **Where the words come from:** the control's name and its kind (button, link, drop-down, check box and so on).
  Never from what you type, and never from the window or page title.
- **Personal-looking names are skipped:** a name that looks like an email address, card number, IBAN or phone
  number (the same checks as *Find and hide sensitive data*) is never written. Password boxes are never written
  either: the caption says only "Click in the password box".
- **No control found:** *Record clicks* writes "Click here". A capture key press, or a capture started from
  SnapDoc's own buttons, leaves the caption empty.
- **Turn it off:** **⋯ > Captions from clicks** is a tick box, on by default. Untick it and new captions are
  empty. Tick it again to turn them back on.
- **Where it shows:** under a caption SnapDoc wrote, the details panel says "Written from your click — button
  “Add to Cart”". That line goes away as soon as you edit the caption.
- **What is saved:** the control's name and kind are kept in your session file (`session.json`), so the line can
  show again after you reopen the session. No Word, PDF, HTML, Markdown or JSON report includes them.
- **Works best in apps that support screen readers.** SnapDoc reads the control through Windows UI Automation,
  the same interface screen readers use, so apps that expose their controls give the best captions. Smart
  captions work on Windows only. On other systems no control is read: *Record clicks* writes "Click here" and
  other captions are empty.

## Marking up screenshots
Above the preview is one row of tools. Click one, or press its letter key.

| Tool | Key | What it does |
|---|---|---|
| Select | V | Pick, move or delete one mark |
| Box | R | Drag a box around a button or error |
| Ellipse | E | Drag to circle something |
| Line | L | Drag a line (Shift = straight) |
| Arrow | A | Drag an arrow (Shift = straight) |
| Highlight | H | Drag like a highlighter pen over text |
| Badge | N | Click to place numbered badges 1, 2, 3... |
| Text | T | Click, type a label, Enter to place it |
| Redact | O | Hide sensitive data |
| Crop | C | Drag over the part to keep |

- **Highlighter pen:** with Highlight, press and drag to draw freehand where your hand goes, like a real
  highlighter. Hold **Shift** when you press to draw a straight line instead. The text under the stroke stays
  dark, and a stroke that crosses itself does not get darker. The width button works too (Thin, Medium,
  Thick...); Medium is a good size for one line of text. Highlights drawn as boxes in older sessions still
  open and can be moved.
- Press the same key again, or **Esc**, to put the tool down (dragging then pans). With Select and a mark
  selected, Esc only deselects it first.
- Letter keys work while the editor has focus, and not while you are typing in a caption, note or text label.
- **Colour:** click the colour circle to pick a colour for the tool you are using; it shows only that
  tool's colours plus your recent ones. Type a hex code like `1E88E5` and press Enter for an exact colour.
- **Width:** the width button opens Thin, Medium, Thick, Extra thick or Custom. The colour and width
  buttons hide for tools that do not use them.
- **Undo / Redo** are icons; **Clear marks** and **Reset crop** are in the **⋯** menu of the mark-up row.

Marks are stored separately. Your original screenshot is never changed; marks are added only
in the preview and the exported report, so you can always remove them.

## Find and hide sensitive data
SnapDoc can look for personal or secret values in a screenshot, so you can black them out before
you share the report. You stay responsible for the report: the finder can miss values, so always
check each screenshot yourself.

**Where to find it:** click the **shield button** right after *Redact* in the mark-up row, or press
**Ctrl+Shift+D** (it works even while you type in the caption box). The shield's small arrow offers:

- **On this step** checks the current step only.
- **On all steps** checks every step in one go.

The same two items are also in the row's **⋯** menu. The shield is greyed out while a search runs or when no
step is selected. If text recognition is not installed yet, the shield opens its setup window.

**What it looks for:**

- email addresses
- card numbers (checked with the card-number check, so dates and order numbers are not flagged)
- IBAN bank account numbers
- phone numbers
- IP addresses
- login tokens (JWT) and API keys

**Choosing what to hide:**

1. Each value it finds gets an outline on the screenshot, as a proposal. A label shows how many are
   selected, for example "Sensitive data: 3 of 4 selected".
2. Every proposal starts selected. Click an outline to unselect it; click it again to select it.
3. Press **Redact selected** to add black boxes over the selected values.
4. The black boxes are ordinary marks, added as one undo step, so **Undo** removes them, or you can
   select one and delete it. Black is used because blurring or pixelating can leave parts of the
   original readable.
5. **Dismiss** forgets the proposals and changes nothing. **Cancel** stops a check that is running.

**Redact all selected** applies the same choices to every step, and **Next step ›** moves through
the steps one by one. These two belong to the all-steps check.

**Copy text:** right-click a step and choose **Copy text** to put the text shown in the screenshot on
the clipboard, one line per row of text. Text you hid with a redaction, or cropped away, is not copied.

**The one-time text-recognition download:** finding sensitive data needs a text-recognition pack.
The first time you use it, SnapDoc asks you to download it. It is about 95 MB, and it comes only from
`files.pythonhosted.org` (the Python package site). You download it once, it is checked against a
fingerprint, and then it stays on your PC. If your network blocks that address, ask IT to allow it.

While it downloads, the window says "Downloading 34 of 95 MB…", then "Unpacking…", then "Text recognition
is ready". After that, finding sensitive data and **Copy text** just work and never ask again.

### Text recognition won't start
If the files are on your PC but the engine can't start, **Find sensitive data** and **Copy text** open the
setup window with a "needs repair" message and a **Download** button. Click it to get the files again.
If that fails too, you see one clear message and the folder, with an **Open folder** button.

To start clean by hand:
1. Close SnapDoc.
2. Delete the folder `%LOCALAPPDATA%\SnapDoc\ocr\1\` (paste that into the Explorer address bar).
3. Start SnapDoc, use **Find sensitive data**, and click **Download** again (about 95 MB).

The pack is checked automatically: every Windows build downloads the real pack and reads an email address
from a test picture before a release, so a broken pack is caught before you install it. If it still fails,
send the log (`Documents/SnapDoc/snapdoc.log`) to the project owner.

**Your screenshots and text never leave your PC.** Text recognition runs on your computer. The only
internet use is the one-time download above, and it sends nothing about your screenshots.

## Report settings
The report options are in two places:
- **The Report section of the details panel** (on the right, under the result and notes) holds the three fields
  you fill in once per test run: **Test case ID**, **Tester** and **Environment**.
- **The Export dialog** holds everything else: **Title**, **Description**, **Image quality**, **Header**,
  **Footer**, **Template**, **Show capture time on each step**, **Page numbers in footer**,
  **Include OS, screens and SnapDoc version** (on by default; untick it to leave those details out),
  **Cover page**, **Table of contents**, **Screenshots per page**, **Logo**, and the **Watermark**.

To open the Export dialog without exporting, choose **⋯ > Report settings…**. Press OK to keep your
changes, or Cancel to change nothing. Clicking **Export** opens the same dialog (see *Export* below).

Template choices: Letter or A4, portrait or landscape, compact margins, and **Navy and sky (Letter)**, which
has navy headings and blue table borders in Word, PDF and HTML reports. Use it with the *Navy and sky* theme,
or on its own. (It uses blue colours only; there is no company logo, so add your own under **Logo**.) Older
SnapDoc versions don't know this template and use Standard instead. You can add your own
as a JSON file in `Documents/SnapDoc/templates/`; it appears in the list on the next start.
The Export dialog opens big enough to show every control (about 880 x 620, never bigger than your screen)
and remembers the size you leave it at. The three header fields stay a sensible width on wide screens;
a long Test case ID scrolls inside its box and shows in full as a tooltip.
The window title shows the report title and step count.

## Report layout and logo
In the Export dialog, under **Template**: tick **Cover page** (title page first) and **Table of
contents**, set **Screenshots per page** to 1 or 2, and press **Logo → Choose…** to pick a PNG or
JPEG (**Clear** removes it). An unreadable file shows a red note and is not used. The logo belongs
to this report only; for a team logo add `"logo": "acme.png"` to a template JSON in
`Documents/SnapDoc/templates/` (a relative path is read from that folder).

## Watermark
Tick *Show watermark* in the Export dialog, and set the text (default "DRAFT"). The small page
picture in the dialog shows it live; it appears on every page of a Word or PDF export.

## Export
**Export report** is one blue button. Click it and the **Export dialog** opens first: pick the format on the left,
set the report options in the middle, and check the page picture on the right. Press OK, then choose where to
save. Cancel stops without exporting. Choosing a format from the Export button's arrow menu opens the same dialog.
The format you export with becomes the new default. The file opens when it's done. If saving fails, the file is
probably open in another program (Word, Acrobat...): close it and retry.
- **Word / PDF:** the evidence report to hand to a person.
- **HTML:** one web page you can email or open in a browser.
- **Markdown:** a `.md` file plus its own pictures folder, for wikis and Git. Saving `Login test.md`
  makes `Login test_md_images/` next to it; keep the two together.
- **JSON:** the same run as data, for scripts and test-management tools (not for reading). It
  has its own pictures folder too (`Login test_json_images/`); keep the two together.

Each report has its own pictures folder, so saving several reports in one place is safe. Saving a report
again under the same name replaces only its own `step_01.png`, `step_02.png`, ... pictures; other files
in that folder stay. A very long name is shortened in the folder name. If you rename a report, don't rename
its folder, or the pictures won't show. Reports saved by an older SnapDoc use a shared `images/` folder,
which is left as it is.

If the file is over 20 MB, a bar at the bottom of the window warns you that it may be too big to email. For a
Word, PDF or HTML report the bar also offers **Re-export at Standard**, which saves a smaller copy without
opening the dialog. Dismiss the bar with **×**.

### Image quality (file size)
Word, PDF and HTML reports shrink the screenshots so the file stays small enough to email. Pick the
choice in the Export dialog under **Image quality**, or in the Export button's arrow menu under **Quality**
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
These are the keys in the default **F-keys** preset.

| Key | Action |
|---|---|
| F9 | Capture full screen |
| F10 | Capture region (drag; Esc cancels) |
| Shift+F10 | Repeat region (the same box as the last region) |
| F11 | Capture the front window (Windows) |
| F8 | Start or stop recording (each click is captured as a step) |
| Ctrl+Shift+P / Ctrl+Shift+F | Mark the step Pass / Fail |
| P / F / B / 0 | With the steps list selected: Pass, Fail, Blocked, or clear the result |
| Delete | Remove selected step(s) |
| V, R, E, L, A, H, N, T, O, C | Mark-up tools: Select, Box, Ellipse, Line, Arrow, Highlight, Badge, Text, Redact, Crop |
| Esc | Put the current tool down (or deselect a mark) |
| Ctrl+scroll | Zoom in or out at the pointer |
| Ctrl+- / Ctrl+= | Zoom out / zoom in |
| Ctrl+0 / Ctrl+1 | Fit the whole screenshot / 100% (actual size) |
| Ctrl+Z / Ctrl+Y (or Ctrl+Shift+Z) | Undo / redo marks |
| Ctrl+C | Copy the selected step's image to the clipboard |

The tool letters work while the editor has focus, and not while you are typing in a caption, note or text label.

### Change the capture keys
**⋯ > Shortcuts…** lists five keys: *Full screen*, *Region*, *Repeat region*, *Window* and *Start or stop
recording*. Click a key box and press the new key (add Ctrl, Alt or Shift if you like), or pick a preset:
**F-keys (F8 to F11)**, **Print Screen family**, or **Ctrl+Shift+digits**. **Reset** puts one key back to its
default. Press **Save** to apply. The toolbar tooltips then show the keys you chose.

The dialog tells you when a key needs attention:
- **"Also used by …"**: two actions share one key. **Save** stays greyed out until you pick a different key.
- **A warning note** under the row, for example "F10 also opens the menu bar in most apps": Windows or a common app
  uses that key too. It is only a warning, so you can still Save.
- **"… is used by another app"**: Windows refused the key. SnapDoc keeps the old key on that row, says so, and
  the dialog stays open so you can pick another key.

## FAQ
**F9/F10 don't work when SnapDoc is in the background.** On Windows the capture keys work from any app,
even when SnapDoc is minimized. On macOS they need *Accessibility* permission; otherwise they only work
while SnapDoc is focused.

**Where are my screenshots?** In `Documents/SnapDoc/sessions/`, one folder per session.

**Can I build a report from automated test screenshots?** Yes, from the repository:
`snapdoc-report path/to/screenshots --title "Checkout" --pdf` (or `python report_from_folder.py …`).
File names become captions.

**Something went wrong. Where is the log?** `Documents/SnapDoc/snapdoc.log`.

**Region capture across two monitors?** A region stays within one screen; capture each screen separately.

**Linux shows a black screenshot.** You're on Wayland; log in with an X11 session.
