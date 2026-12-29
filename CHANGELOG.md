# Changelog

All notable changes to SnapDoc. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/) (MAJOR.MINOR.PATCH).

## [Unreleased]
### Changed
- **File size rule:** files are split by job. The test now fails only above 1000 lines (Pylint's
  default) and warns above 300 (project guideline). Step editing moved out of `main_window.py`
  into `gui/step_flow.py` (211 lines left in main_window, no behaviour change).

### Added
- **Undo delete:** an "Undo delete" button on the step list puts deleted steps back where they were, with
  caption, result, notes and marks. After a delete the next step is selected instead of the first.
- **Multi-line results:** Expected and Actual now hold several lines, so a pasted error log keeps its line breaks in the app and in reports. The boxes start two lines high, grow to four, then scroll.
- **PDF text in any language:** names and notes in Nepali, Hindi, Chinese, Polish, Czech, Vietnamese, Greek and
  Cyrillic are now readable everywhere in a PDF report: title, captions, notes, contents page, header, footer and
  watermark. PDFs now use the Noto Sans font, so line breaks may move a little. The app is about 16 MB bigger.
- **Long watermarks fit:** a watermark wider than the page is made smaller, so it stays on one line inside the page.
- **Letters SnapDoc can't draw** (such as Korean or Arabic) print as a white box, and the log names the script.
- **Known limit:** Nepali looks right on the page, but searching or copying it from a PDF is unreliable.
- **Export warns about missing screenshots:** if some steps have no screenshot file, Export now says how many will be left out and offers Export anyway or Cancel.
- **A deleted screenshot no longer causes errors:** the preview names the missing file, copy, auto-fit and duplicate show a message, the caption and notes can still be edited, and Replace repairs the step. Replace keeps the marks and redaction boxes, removes the crop, and asks you to check the marks, as they may not line up with the new picture.
- **Replace screenshot:** a crop on the old picture is now removed when the new one has a different size, so it isn't cut to a sliver.
- **Blocked button stays on screen:** in a small window or a narrow step list, the Pass, Fail and Blocked buttons on each row get a little narrower instead of being cut off.
- **Long PDF headers and footers fit the page:** a long title, header or footer is now shortened with "…"; the page number and the logo stay fully visible.
- **Better sensitive-data search:** finds passwords (only the value is blacked out), Bearer tokens, Stripe and AWS secret keys, IPv6 addresses and US Social Security numbers, and no longer calls order or build numbers phone numbers.
- **Missing screenshot:** if a screenshot file is missing when a session opens, its step is now hidden but kept (caption, result, notes, marks) and comes back when the file does. Before, saving deleted it.
- **A failed capture brings SnapDoc back:** if anything goes wrong while taking a screenshot, the window returns (also from the taskbar) with a short message, the next capture works, and the details go to the log.
- **Decision (ADR 0007):** PDF reports will ship with their own open fonts, so names in Polish, Czech, Nepali and Chinese print properly. The fix itself is a follow-up card.
- **PDF screenshots:** two screenshots with the same layout but different colours (a green bar, then a red one) no longer show the same picture on both steps of a PDF report.
- **Fix: each Markdown and JSON report has its own pictures folder.** Saving a second report in the same
  place no longer replaces the first report's screenshots. The folder is now `<report name>_md_images/` or
  `<report name>_json_images/` instead of `images/` (scripts that hard-code `images/` need to read the
  `image` value instead). Old `images/` folders are left alone, and only `step_NN.png` files are replaced.
- **Quick card keeps your caption:** text typed on the card is now saved when the next capture or a recording starts, when the card times out and when you quit SnapDoc. A card you didn't type in no longer overwrites a caption typed in the main window.
- **Quick card kept out of screenshots:** SnapDoc's pop-up card now closes as soon as the next capture or a recording starts, so it no longer appears in your evidence.
- **Results in HTML and Markdown reports:** each step now shows Pass / Fail / Blocked, Expected and Actual, as the Word and PDF reports do.
- **Long notes no longer break a report:** a long error log in Expected or Actual now exports to Word
  and PDF in full. The screenshot stays readable and moves to the next page when the notes leave too
  little room (before, Word export failed and PDF drew the picture upside down). PDF now also keeps
  your line breaks, as Word did.
- **One New capture button:** the toolbar now has a single **New capture** button. Its main click repeats the last mode you used (Region the first time); the arrow lists Region, Window, Full screen, Repeat last region, the delay and the screen. "Record" is now "Record clicks" and "Export Word" is now "Export report" (the last format is in its tooltip and menu), so no label is cut off.
- **Step details panel:** the caption, Pass / Fail / Blocked result and Expected / Actual notes of the open step now sit in a panel on the right, with the report's Test case ID, Tester and Environment below them and an "Edit report details…" link. The screenshot gets the whole middle of the window. Drag the divider to resize the panel; SnapDoc remembers the width.
- **Click caption wording:** SnapDoc can now turn a clicked control ("button named Add to Cart") into a test-step caption (Click “Add to Cart”). Names that look like personal data, and password boxes, are never written. Logic only; the capture cards use it next.
- **Read the clicked control (Windows):** SnapDoc can now ask Windows which control is under a click or has the keyboard focus (name, kind, drop-down it sits in, check-box state) so a later card can write the caption. Never reads typed text; a password box is reported without its name. `scripts/uia_probe.py` lets you try it.
- **UI Automation probe fixes:** `scripts/uia_probe.py` now stops after the requested clicks, prints each line at once, exits cleanly and ignores clicks in its own window. Controls with no name now borrow the name of their label, or of the named button/link/tab around them.
- **Check-box captions:** the tick state is read after the click (about 0.5 s later, as measured on Windows with Chrome), so a box that is unticked now gets "Untick" and one that is ticked now gets "Tick". The recorder must wait about 0.5 s before asking.
- **Smart captions in the installed app:** the Windows build now generates and bundles the UI Automation wrapper, and `--self-test` fails with a clear "UI Automation" message if it can't load.
- **Caption source (data only):** SnapDoc now remembers which control a caption was written from. It is kept in the session, dropped when you change the caption, and never written into any report.
- **Recorder captions:** each step recorded with **Record clicks** is now captioned from the control that was clicked, e.g. `Click “Add to Cart”`, instead of "Click in <window title>". When the control is unknown the caption is "Click here"; the window title is never used. With auto-captions off the caption is empty. The control's kind and name are kept as the step's caption source (session only, never exported).
- **Hotkey captures are captioned from the focused control:** press the capture key right after opening a drop-down and the caption reads `Open the “Size” drop-down`. The page title is no longer used. Captures started from SnapDoc's own buttons, and captures where no control is found, get an empty caption.
- **Caption source:** the step details panel says "Written from your click — button “Add to Cart”" under a caption SnapDoc wrote, and hides it once you edit. More > **Captions from clicks** turns click captions on or off.
- **Guides for Round 12:** the user guide now describes the New capture button and its menu, Record clicks, the three panels and the Pass / Fail / Blocked buttons, and has a Smart captions section (where the words come from, the privacy rules and how to turn them off with ⋯ > Captions from clicks). The UI spec and architecture notes now cover Round 12 too.
- **Fix:** the right-click "Main" tick box that hid the toolbar for good is gone (card 106, option 2).
- **Highlighter stroke mark:** a new free-form `Marker` mark follows a path like a real highlighter pen. Text under it stays dark and a stroke crossing itself is not darker. The pen tool that draws it comes in card 101; old box highlights are unchanged.
- **Highlighter pen:** the Highlight tool (H) now draws freehand where you drag, like a real highlighter; hold Shift when you press to draw a straight line. The width menu works for it too (Medium = 18 px).
- **Find sensitive data button:** a shield button now sits right after Redact on the mark-up row. Click it to search this step; its small arrow offers "On this step" / "On all steps". Ctrl+Shift+D does the same, even while you type in the caption box. The button is greyed out while a search runs or when no step is selected. If text recognition isn't installed, it opens the setup dialog. The ⋯ menu keeps both items.
- **Guides for Round 11:** the User Guide now covers the highlighter pen, the shield button, the Navy and sky theme and template, Fit at 100 %, and a "Text recognition won't start" section; the Developer Guide explains the `Marker` mark and the OCR unpack step.
- **Text recognition repair:** if the text-recognition files are found but fail to start, Find sensitive data (one step or all steps) and Copy text now open the setup dialog with a "needs repair" message and a button to download the files again. If the repair fails too, you see one clear message and no loop.
- **Highlighter width menu:** picking Thin/Medium/Thick on a selected highlighter stroke now gives the same thickness the pen draws (Medium = 18 px), and the menu ticks the matching preset.
- **Export dialog fits its controls:** it opens about 880 x 620 (never over 90% of the screen), no sideways scroll bar, every drop-down arrow visible; it remembers the size you leave it at. Format list rows show their icon.
- **Find sensitive data works after the download:** the text-recognition pack is now unpacked after it is downloaded, so SnapDoc finds it and stops asking you to download it again. Testers who already have the files only need to click download once more; nothing is fetched.
- **Text-recognition setup says what happened:** the pop-up shows "Downloading 34 of 95 MB…", then "Unpacking…", then "Text recognition is ready" (OK, or closes after 1.5 s). If the engine can't start it shows the reason and the folder with an Open folder button, and never offers Download again.
- **Windows build checks the real text-recognition pack:** the build now downloads the real pack and reads an email address from a test image with the built app, so a broken download or unpack is caught before a tester installs it. (CI only; the app is unchanged.)
- **"Navy and sky" theme:** More > Theme now offers a navy and blue light theme (Export button `#0076BC` with white text, navy pressed state and focus ring); the choice is remembered, and the toolbar button cycles Light, Dark, Navy and sky, System.
- **Navy and sky report template:** a new "Navy and sky (Letter)" template with navy headings and brand-blue table borders, for Word, PDF and HTML reports.
- **Fit keeps small screenshots sharp:** Fit no longer enlarges a screenshot that already fits; it shows it at 100 %. Big screenshots still shrink to fit, and + / the wheel still zoom in.
- **Compact header and tips:** the Test case ID, Tester and Environment fields now stay at a sensible width (180 / 240 / 240 px max) on the left, and the first-run tips sit together with "Got it" on the right. A long Test case ID scrolls inside its field and shows in full as a tooltip.
- **Cheaper CI:** pull requests run quick checks only (lint, types, tests on Python 3.12; none on drafts or docs-only PRs). The full set (three Python versions, real OCR tests, Windows build) runs on `main` and on the merge train's `integration/**` batch. Each push runs once instead of twice, and a newer push or merge cancels the older run. To build one PR's installer, use Actions → build-windows → Run workflow.
- **Docs:** the developer guide's layer diagram names `report_header` instead of the removed settings panel; the Export dialog's comment says Export opens it.
- **Round 10 guides:** the user guide covers the Shortcuts dialog and presets, the Export dialog (report settings moved there), the header strip, the quick card, mini mode and first-run tips. The architecture guide has a new "Add a hotkey action" recipe, and the "Add a report setting" recipe now uses the report form. The UI spec describes the Mica backdrop (Windows 11) and the layout without the side panel.
- **Header strip:** the settings panel on the right is gone. Test case ID, Tester and Environment now sit in a thin strip above the screenshot, so the editor gets about 320 px more width. Everything else is in the Export dialog, also reachable from **⋯ › Report settings…** without exporting.
- **Shortcuts dialog:** More › Shortcuts… lets you press new keys for each capture action or pick a preset (F-keys, Print Screen family, Ctrl+Shift+digits). Two actions on one key block Save; keys Windows or common apps already use show a warning; a key the system refuses keeps its old key and says so. Toolbar tooltips show the keys now in use.
- **Toolbar fits small windows:** when the button labels don't fit, the toolbar switches to icons (the tooltips still name each button), and the Export button keeps its label longest. Labels come back when the window is wide again.
- **Mica backdrop:** on Windows 11 (build 22621+) the window and toolbar use the soft Mica background; other systems look the same as before.
- **First-run tips:** a thin strip above the mark-up row shows three tips (capture with your region key, caption, export) until you click **Got it**. It stays hidden after that.
- **Capture and record use your saved keys:** the capture keys and the record key now come from the saved hotkey choice (defaults stay F9, F10, Shift+F10, F11 and F8). The status bar and the "capture a region first" and "Press … to stop" messages name the keys you actually use.
- **Export opens the Export dialog:** clicking Export (or choosing a format) now shows the Export dialog first, with the last format selected. Press OK to see the save dialog; Cancel changes nothing. Options you change there (such as Watermark) update the side panel too. "Re-export at Standard" skips the dialog.
- **Result colour on step rows:** each step in the list now has a 3 px coloured bar on its left edge (green Pass, red Fail, amber Blocked); rows with no result have none. The dot stays, and each row now has screen-reader text that names the result.
- **Focus goes back to your app:** after you click Pass, Fail, press Enter in the caption or click Undo on the quick card, the window you were testing in comes back to the front, so your next key press goes there. (Windows only.)
- **Windows system hotkeys (module only):** new `snapdoc.hotkey_win` asks Windows to hold SnapDoc's capture keys, reports a key another app already owns with a plain message, and does nothing on other systems. It is not wired into the app yet.
- **Export dialog with a page sketch:** a new Export dialog holds the format list, the report options and a small picture of the page that redraws as you change template, screenshots per page, cover page or watermark. Not yet wired into the Export button (card 81).
- **Step card header:** each step now reads "Step 2 of 5" above the screenshot, the caption box grows from one to three lines (Enter finishes editing), and Pass / Fail / Blocked are filled colour chips next to it.
- **Quick card after each capture:** a small always-on-top card appears in the screen corner with the thumbnail, a caption box, Pass, Fail, Mark up and Undo capture. It never takes focus and fades after 6 seconds unless the pointer is over it or the caption box is in use. Turn it off under ⋯ › Show quick card after capture.
- **Tests:** removed the 300-line "consider splitting" warning from `tests/test_architecture.py`, to match the docs
  (the guideline was dropped there earlier). The 1000-line limit (Pylint's default) still fails the test.
- **Process:** card PRs are merged as soon as every check is green and there are no conflicts (CLAUDE.md).
- **Hotkey bindings (logic only):** capture keys are now data in `snapdoc/hotkeys.py`, with three presets (F-keys, Print Screen, Ctrl+Shift+digits), a duplicate-key check and plain warnings for keys Windows or browsers already use. The GUI will use it in later cards.
- **Hotkey decision (ADR 0005):** on Windows, capture hotkeys will use the system hotkey API (`RegisterHotKey`), so keys stop reaching the app under test and clashes with other apps are reported; macOS/Linux keep pynput.
- **Report form as flat cards:** the report settings now live in a reusable `ReportForm` widget, drawn as flat cards with one border each; the settings panel uses it, and the Export dialog can reuse it next.
- **Mini mode:** fold SnapDoc into a slim floating bar (Region, Window, Full, Record, step count, Export). Open it from the ⋯ menu; ⤢ brings the full window back. The bar remembers where you left it.
- **OCR spike measured:** ADR 0004 now holds real numbers for RapidOCR (100% of values read, 0.61 s per 1920x1080 image on a 4-core Linux container, so the 3 s budget is met).
- **All-steps sensitive-data search now works:** "Find sensitive data on all steps" checks every step, Next step › selects the step in the list, and Redact all selected adds one black mark set per step (one undo step each) with a single autosave.
- **OCR decision (ADR 0004):** text recognition will use RapidOCR, downloaded on first use (about 95 MB, pinned and hash-checked); screenshots never leave the PC. `scripts/ocr_spike.py` measures OCR engines on made-up screenshots.
- **Sensitive-data finder (logic only):** `find_sensitive` spots emails, card numbers, IBANs, phone numbers, IP addresses, JWTs and API keys in recognised text and returns where each sits, ready for auto-redact once text recognition lands.
- **Redaction review model:** suggested redactions are held in memory (`Review`), accepted or dropped one by one, and added as black Redact marks in one undo step; the found text is never saved to session.json.
- **Local text recognition (engine module):** `snapdoc.ocr` reads the text in a screenshot on this PC (`available()`, `recognize()`, `OcrUnavailable`). The engine loads only on first use and is not in the installer; it comes from the optional download pack.
- **OCR file download (engine only):** `snapdoc.ocr_models` downloads the optional text-recognition files (about 95 MB) once, checks each one's SHA-256, and tells the tester which host and folder to use if the network is blocked. No screen for it yet.
- **Find sensitive data:** the mark-up row's ⋯ menu can now look for emails, phone numbers, card numbers and secrets on the current step, outline each one, and black them out in one click (**Redact selected**). Text recognition runs on this PC only, and the found text is never saved.
- **Text recognition download prompt:** "Find sensitive data" now offers the one-time text-recognition download (size, source host, screenshots stay on your PC) with a progress bar, instead of just saying it isn't installed.
- **Copy text from a step:** right-click a step and choose "Copy text" to put the text shown in the screenshot on the clipboard, one line per row of text. Redacted and cropped-away text is never copied.
- **Find sensitive data on all steps:** the mark-up ⋯ menu can check every step in one go (progress "Checking step 3 of 5…" with Cancel), then shows "Sensitive data: 4 found on 2 of 5 steps" with Redact all selected, Next step › and Dismiss. Toggles are kept per step; Redact all selected adds black marks to every step as one undo step each.
- **Docs for text recognition and sensitive data:** the User Guide has a "Find and hide sensitive data" section (what it finds, choosing and redacting, Copy text, the one-time ~95 MB download from files.pythonhosted.org, and that screenshots and text never leave the PC). Architecture has a recipe for adding a sensitive-data detector. "Find sensitive data on all steps" is marked *(coming soon)*: the menu item shows, but `RedactionFlow.steps_provider`, `goto_step` and the `allRedactionsAccepted` handler are not connected in the app yet (follow-up card).
- **Image quality presets (data only):** `ReportSettings.image_quality` (Original, High, Full size compact, Standard) and `export/image_quality.py` can shrink screenshots to about a quarter of their size. Exporters and controls follow in cards 59 and 60.
- **Smaller Word, PDF and HTML reports:** these exports now use the report's image quality (Standard by default), so a 7-step report drops from about 13 MB to a few MB. Markdown and JSON still copy the original screenshots. A size-budget test keeps it that way.
- **Image quality choice:** pick Original, High, Full size compact or Standard in Report settings or in the Export arrow menu under Quality, with an estimated file size for each.
- **Export size feedback:** after an export the status bar shows the file name, size and image quality (e.g. `Exported report.pdf, 2.4 MB (Standard)`). Files over 20 MB show a small notice with a `Re-export at Standard` button instead of a pop-up.
- **Smaller PDF reports:** a PDF is now about the same size as the Word report with the same screenshots (before: 1.5 to 1.7 times bigger). Screenshots keep their exact pixel size.
- **Settings panel button:** "Report settings" and one collapse/expand button now share a header row. When the panel is folded the button stays visible at the top of the strip, so the settings can always be reopened. A checkable "Report settings" item in the ⋯ More menu does the same, and the side panels can no longer be dragged to 0 px.
- **Colour picker readable again:** the colour pop-over now sits on a solid panel in light and dark themes, so "Custom colour…" and the hex field no longer disappear over a busy screenshot.
- **Window keeps its place:** SnapDoc now returns to the same position, size and state (normal, maximized or snapped) after every capture, including cancelled and failed ones.
- **Flat buttons and thin dividers:** toolbar, mark-up, step-header and settings buttons are flat (no border at rest; hover, pressed and checked fills only), menu buttons show a chevron beside the label (none on the dots buttons), checked check boxes show a white tick, and pane and tool-group dividers are 1 px lines.
- **Compact step list:** rows are about 66 px tall with 96 x 54 px thumbnails, captions stop at 2 lines ending in "…" (the full caption is the tooltip), the list has no horizontal scroll bar, and the step-header icons are re-tinted when the theme changes. The editor shows the image info on the left of the zoom row, the zoom buttons are flat, and the Expected/Actual placeholders are short.
- **Report settings in three boxes:** the settings panel now groups its fields into Report, Layout and Watermark boxes with labels above the fields, a compact Logo row, and a scroll bar when the window is short (the title and hide button stay put).
- **UI render script:** `python scripts/render_ui.py out/` saves pictures of the real window (main, settings collapsed, colour pop-over) in light and dark, so UI pull requests can be compared with the mockup.
- **Design tokens:** the app theme now has 22 colour tokens (hover, pressed, disabled, focus, success, danger, warning), corner-radius, spacing and type-size tables, and the Windows 11 blue; all text pairs meet WCAG AA (4.5 : 1). Buttons get hover/pressed/checked/disabled/focus states, and the app font is Segoe UI Variable 14 px.
- **Refreshed icons:** every toolbar button now has its own Fluent-style outline icon (Repeat, Record, Duplicate, Replace and Auto-fit no longer borrow another button's glyph), and the mark-up tools (select, box, ellipse, line, arrow, highlight, badge, text, redact, crop) have glyphs ready for the new tool strip.
- **Step list header:** above the step list, "Steps · N" now sits next to 28 px icon buttons (Duplicate, Replace image, Move up, Move down, Delete, and a menu with Auto-fit all). The right-click menu also gained Duplicate, Replace image, Move up and Move down. Status dots on thumbnails now follow the theme colours.
- **Grouped command bar:** the toolbar now reads Region, Full screen, Window, Repeat, Record, capture options | Import, then the export buttons and a ⋯ menu at the right edge, with text beside 20 px icons. It fits at 1024 px wide. Capture options (delay and screen) sit in one drop-down whose label reads "No delay" or "Delay N s"; ⋯ holds New session, Open session and Theme (Light / Dark / System). Up, Down, Delete, Duplicate, Replace, Auto-fit, Watermark and Theme buttons left the bar (the step list header and settings panel have them). Record turns red and reads "Recording" while on.
- **Export split button:** one accent "Export Word" button replaces the five format buttons. Click it to export in your last used format; the arrow lists Word, PDF, HTML, Markdown and JSON, and the one you export with becomes the new default (remembered between runs).
- **Mark-up bar:** the ten mark-up tools are now one row of icon buttons (Select, shapes, emphasis and labels, redact and crop) with one-letter keys (V, R, E, L, A, H, N, T, O, C); press a key again or Esc to put the tool down. Undo and Redo are icons, "Clear marks" and "Reset crop" moved into a ⋯ menu, and Pass / Fail / Blocked read "✓ Pass", "✕ Fail", "– Blocked".
- **Colour names and presets (data only):** `snapdoc.colours` now names every palette colour, says which palette each tool uses, which tools take a width, and offers the Thin/Medium/Thick/Extra thick width presets. Nothing visible changes until card 47.
- **Colour and width pop-overs:** the long swatch strip is now one colour chip and one width button. The chip opens a pop-over with only the active tool's colours (24 px round swatches, recent colours, "Custom colour…" and a hex field); the width button is a menu of Thin, Medium, Thick, Extra thick and Custom. They hide for tools that do not use them.
- **Preview follows the theme:** the preview canvas, screenshot outline, selection and drag outlines, empty state and region-capture rectangle now take their colours from the active theme (dark canvas in dark mode); the empty state gains a "No screenshot yet" heading.
- **Colour guard:** a test now fails when a GUI file hard-codes a colour outside `gui/theme.py`; the recording indicator and logo warning use the theme's `danger` role, and the colour pop-over swatch falls back to `PALETTE[0]`.
- **Docs for the new UI:** the User Guide now describes the grouped command bar, capture-options menu, step-list header, the tool-key table (V R E L A H N T O C), colour and width pop-overs, the Export split button and Theme under the ⋯ menu, and links the light mockup. ARCHITECTURE.md has an updated toolbar recipe plus "Add a theme colour or text role" and "Add a mark-up tool key"; CLAUDE.md lists the new files and folds in the notes from cards 40-49.
- **Smooth marks:** lines, arrows, ellipses, click markers and badges now have anti-aliased (smooth) edges in the preview, clipboard and every export; boxes and highlights stay crisp.
- **JSON export:** export a report as a `.json` file plus an `images/` folder, for scripts and other tools to read (format: ADR 0002, schema version 1). Marks are counted, never written out, and no host name, user name or file paths are included.
- **Export JSON button:** a "JSON" button after Markdown in the toolbar saves the run as a `.json` file plus an `images/` folder, for scripts and test-management tools. The User Guide now lists all five export formats.
- **snapdoc-report --format:** the folder-to-report command now accepts `--format docx|pdf|html|md|json` (every exporter); `--pdf` still works and cannot be combined with `--format`.
- **Report layout settings (data only):** reports can now remember a cover page, contents list, 1 or 2 screenshots per page and a logo (per report or per template). Nothing looks different yet; the exporters pick these up in the next cards.
- **Word logo and cover page:** the Word report shows your logo at the left of every page header, and with "cover page" on, page 1 holds a large logo, the title, summary table and description with no header or footer. A missing or broken logo file is skipped, never an error.
- **PDF logo and cover page:** the PDF report now shows your logo in the header of every page, and with "cover page" on, page 1 becomes a branded cover (large logo, title, summary, description) with no header, footer or page number.
- **HTML logo and contents:** the HTML report now shows the logo at the top (embedded, so it works offline) and, when "table of contents" is on, a clickable list of steps that jumps to each one.
- **Two screenshots per page (Word):** with "2 per page" on, the Word report puts steps 1+2 on one page, 3+4 on the next, and so on. An odd last step sits alone at the same half-page size. Tall screenshots shrink to fit their half, and steps with status or notes get a slightly smaller picture so the pair still fits.
- **PDF: two screenshots per page:** set "steps per page" to 2 and the PDF puts two steps on each page (an odd last step sits alone). Tall screenshots shrink to fit their half page, and status and notes still fit. One per page is unchanged.
- **Word contents list:** with "table of contents" on, the Word report gets a "Contents" page listing every step as a link to its heading. Entries are pre-filled, so apps that don't update fields (LibreOffice, viewers) still show them; Word refreshes the page numbers when it opens the file.
- **PDF contents page and bookmarks:** with "table of contents" on, the PDF gets a "Contents" page listing every step with its real page number, plus a bookmark per step in the reader's sidebar.
- **Report layout controls:** the settings panel now has Cover page, Table of contents, Screenshots per page (1 or 2) and a Logo picker (Choose… / Clear); a bad logo file shows a short warning instead of a dialog.
- **Auto-fit button:** pick a width (default 1280) and every screenshot wider than that is shrunk in the report. Narrower ones are left alone, and the saved screenshot files never change.
- **Remember report details:** tester, environment, header and footer are now remembered between app runs, so New session pre-fills them. Title and watermark are never remembered.
- **Duplicate / replace a step:** a Duplicate button copies the selected step (caption, notes, marks) right below it; Replace swaps its screenshot from a file and keeps caption, status and notes (marks are cleared if the new image has a different size).
- **Select, move and delete one mark:** a new Select tool picks a single mark, drags it to a new place, and Delete removes just that mark (never the step). Works for every mark kind.
- **Restyle the selected mark:** with the Select tool, a colour swatch or the width box now changes just the selected mark (autosaved); with nothing selected it only changes the next mark.
- **Undo / redo for marks:** Ctrl+Z, Ctrl+Y (or Ctrl+Shift+Z) and two small buttons step the marks of the current step back and forward. Covers add, clear, move and delete; each step has its own history (up to 100 edits, kept in memory only).
- The Select tool now works in the window: drag a mark to move it, press Delete to remove just that mark; both are autosaved.
- **Roomier panels and a friendly empty state:** panels get 12 px padding and 8 px rounded corners, the report settings panel folds to a thin strip with a chevron button (and remembers it), and an empty preview shows a camera with "Press F9 ... F10 ... or Import Images...".
- **Numbered badges and text labels:** new Badge tool (one click places the next number for that step, continuing after reopening) and Text tool (click, type in a small box, Enter places it, Esc cancels; empty text creates nothing). Text is drawn on a semi-opaque box and looks the same in the preview and every export.
- **Recorder mode:** press F8 (or the Record button) and every left click outside SnapDoc becomes a step with a green click marker and the caption "Click in <window title>". Clicks within 0.7 s of the last one and clicks on SnapDoc itself are ignored; the status bar shows a red dot and the step count. Windows only for now.
- **Repeat last region:** after a region capture, Shift+F10 (or the Repeat button) captures the same screen area again with no overlay. It is remembered between runs and the button stays disabled until a region exists.
- **Copy to clipboard:** right-click a step (or press Ctrl+C in the step list) to copy its image with marks, or its caption, ready to paste into Jira, Teams, Paint or Word.
- **Crop:** drag the new Crop tool over a screenshot to keep only that part in the report; "Reset crop" brings the whole image back. The original PNG is never changed.
- **Change notes:** each card now writes `changes/<card>.md`; `python scripts/fold_changes.py` folds the notes into CHANGELOG.md and LEARNING.md, so parallel card PRs no longer conflict.
- **Redact tool:** hide sensitive data with pixelate, blur or black-out. Reports contain only the
  hidden version; the original PNG is untouched.
- **Icon toolbar:** toolbar buttons show a simple icon with the text underneath; tooltips include
  the shortcut (e.g. "Capture the whole screen (F9)"). Icons re-colour when you switch theme.
- **Environment details in reports:** OS, screen sizes and SnapDoc/Python version appear in the
  summary table (setting "Include OS, screens and SnapDoc version", on by default; no host or user name).
- **Click-location marker:** a green ring-and-dot mark (`ClickMarker`) and
  `geometry.screen_to_image` to place a desktop click on a screenshot, including monitors left of
  the main one and high-DPI screens. Building block for auto-capture on click (card 21).
- **Light / dark theme:** a *Theme* toolbar button cycles Light → Dark → System (follows the OS);
  the choice is remembered. Only the app window changes; exported reports look the same.
- **Zoom and pan the preview:** Ctrl+scroll zooms at the mouse, drag (or middle-drag) pans,
  double-click toggles Fit/100 %, zoom bar under the preview, Ctrl+= / Ctrl+- / Ctrl+0 / Ctrl+1.
- **Active-window capture:** *Window (F11)* captures only the window in front (Windows),
  without the taskbar or other windows. Other systems fall back to full screen and say so.
- **Step result:** Pass / Fail / Blocked buttons under the caption (Ctrl+Shift+P / Ctrl+Shift+F),
  optional Expected and Actual fields, a coloured dot on each step in the list, and a
  *Test case ID* report setting. Saved in the session.
- **Step result in reports:** Word and PDF show a coloured PASS / FAIL / BLOCKED label and
  Expected / Actual under each step heading, plus *Test case ID* and *Result: 4 passed, 1 failed,
  0 blocked* on the cover. Reports without statuses look exactly as before. Label colours are
  template fields (`status_pass`, `status_fail`, `status_blocked`).
- **Export HTML and Markdown:** *Export HTML* writes one web page with the screenshots inside
  (opens offline, easy to email); *Export Markdown* writes a .md file plus an `images/` folder for
  GitHub, Jira or a wiki. Marks, summary table and watermark match Word/PDF.
- **Ellipse, Line and Arrow marks:** new tools above the preview; hold Shift while drawing a line
  or arrow to snap it to 45°. The arrow head points to where you let go.
- **Caption from the window title:** on Windows a new capture's caption is pre-filled from the
  window in front (browser name removed, max 80 characters) and selected, so typing replaces it.
  Turn off with the `auto_caption=false` setting.
- **Mark colours and width:** a colour bar under the mark-up tools: one click on a swatch sets the
  colour of new boxes, ellipses, lines and arrows; *More…* picks any colour; the last 8 colours
  you used stay as one-click swatches (kept after restart); four highlight colours; width 1–20 px.

## [0.3.0] - 2026-11-30
### Added
- **Mark up screenshots:** Highlight and Box tools above the preview, plus *Clear marks*.
  Marks are stored separately from the screenshot, so they stay editable.
- **Report templates:** Standard (Letter), Standard (A4), Landscape, Compact; choose under
  *Report settings → Template*. Your own templates: JSON files in `Documents/SnapDoc/templates/`.
- Image operations framework (first operation: resize), applied at export.
- `snapdoc-report --template` and `--templates-dir`.
- CI checks formatting and types, and tests on Python 3.11, 3.12 and 3.13.
### Changed
- Small screenshots are enlarged at most 1.5x in reports, so they stay sharp.
- Session file format version 2 (older sessions still open).
- Code split into small single-purpose modules (see `docs/ARCHITECTURE.md`).
### Fixed
- Word reports could get a blank page after a very tall screenshot.

## [0.2.0] - 2026-11-30
### Added
- Windows installer and portable zip, built and smoke-tested by CI (`--self-test`).
- Error log at `Documents/SnapDoc/snapdoc.log` and an error dialog instead of silent crashes.
- App icon.
### Fixed
- Word export crashed in the packaged app (missing template files).
- Region selections were 1 pixel too large; mixed-DPI multi-monitor region capture.
