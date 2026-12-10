# Owner feedback review (2026-12-10)

The owner tested SnapDoc 0.3.0 as a customer (installer from the Windows build, 12- and 14-step sessions) and
sent three screenshots with six points. This page is the BA research behind Round 11 (cards 92-103). Each point
says what was seen, what the code does, the cause, and which card fixes it.

Labels: **[Standard]** = an industry standard (source named), **[Best practice]** = common practice,
**[Our choice]** = a decision for this project only.

## 1. Export dialog is cramped (card 92)
**Seen:** the Export dialog opens about 640 x 570 px. The options column is narrower than its fields, so a
horizontal scroll bar appears and the drop-down arrows of *Image quality* and *Template* are cut off. The
format list is a plain white list with no icons, unlike the rest of the app.
**Cause (code):** `gui/export_dialog.py` never sets a size, so Qt picks the smallest size the layout allows.
The options (`QScrollArea`) and the page sketch both get stretch 1, so the sketch takes half the width while
the form is squeezed; the scroll area allows horizontal scrolling instead of growing.
**Fix:** open at a size where every control fits (about 880 x 620, never bigger than the screen), give the
form the width it needs and the sketch a fixed column, turn horizontal scrolling off, remember the size,
and show the format icons the Export menu already uses.
Sources: Microsoft Windows app design, "Dialogs" (dialogs should show their content without scrolling sideways)
**[Best practice]**; Qt `QScrollArea` docs (horizontal policy) **[Standard API]**.

## 2. A "Spectrum" look (cards 96, 97)
The owner asked us to pretend SnapDoc is used inside Spectrum (Charter Communications) and to research its colours.
No official public brand guide was found, so the values below come from palette sites and a 2017 Spectrum
retail guide, and must be checked against the company's own brand files before anything ships to them.

| Colour | Hex | Where it was found | Use in SnapDoc |
|---|---|---|---|
| Spectrum navy (Prussian blue) | `#003057` | brandpalettes.com; 2017 retail guide; designpieces.com | Report headings, title bar strip, pressed buttons |
| Spectrum electric blue | `#0099D8` | brandpalettes.com; 2017 retail guide | Accent in the **dark** theme and decorative lines only |
| Logo blue | `#0076BC` | brandpalettes.com; colorswall.com | Accent and Export button in the **light** theme |
| Logo grey | `#77787B` | brandpalettes.com; colorswall.com | Decorative only (borders); too light for text |

Contrast, measured with the WCAG 2.2 formula (AA needs 4.5 : 1 for text, 3 : 1 for icons) **[Standard: WCAG 2.2 SC 1.4.3 / 1.4.11]**:

| Pair | Ratio | OK for |
|---|---|---|
| white text on `#003057` navy | 13.5 | everything |
| white text on `#0076BC` logo blue | 4.9 | text (AA) - use for the Export button |
| white text on `#0099D8` electric blue | 3.2 | icons and large text only, **not** button text |
| `#77787B` grey on white | 4.4 | borders only, **not** text (use `#5C5D60`, 6.6) |
| `#0099D8` on a dark panel `#1B1F24` | 5.2 | dark-theme accent text |

So the brand's bright blue cannot carry white button text; the darker logo blue can. Navy works for headings.
**Owner decision (2026-12-10):** the theme and template are called **"Navy and sky"**, so SnapDoc stays shareable outside one company.
**Trademark note [Best practice]:** a colour theme is fine; do not ship Spectrum's logo or name it as an
official Spectrum product. Testers can add their own company logo with the existing report logo setting (card 28).
Sources: [brandpalettes - Charter Spectrum](https://brandpalettes.com/charter-spectrum-logo-colors/),
[brandpalettes - colour codes](https://brandpalettes.com/charter-spectrum-color-codes/),
[designpieces](https://www.designpieces.com/palette/spectrum-color-palette-hex-and-rgb/),
[colorswall](https://colorswall.com/palette/3943), [brandfetch](https://brandfetch.com/spectrum.com).

## 3. What else the screenshots show (cards 98, 99)
| Seen | Cause | Card |
|---|---|---|
| A 956 x 488 screenshot is shown at **139 %**, so it looks blurry | `viewport.fit_zoom` lets "Fit" enlarge small images up to `MAX_ZOOM` | 98 |
| On a 1920 px window, *Test case ID*, *Tester* and *Environment* fields are each ~600 px wide | `report_header.py` gives every field stretch 1 | 99 |
| The three first-run tips are spread across the whole width, far apart | `first_run.py` gives each tip label stretch 1 | 99 |
| Steps 9, 10 and 11 all have the caption "Test Evidence Report.pdf - PDFgear" | caption is pre-filled from the window title (card 19), so repeat shots of one window repeat the caption | no card: working as designed; the quick card (86) is where a tester types a better one. Revisit if testers keep exporting duplicate captions. |
| The DRAFT watermark covers the preview | the preview paints the watermark live on purpose (so you see it before export) | no card |

Sources: Windows Photos and Snipping Tool open small images at 100 %, not enlarged **[Best practice]**;
Fluent 2 layout guidance: size inputs to their expected content **[Best practice]**.

## 4. Highlighter is a box, not a pen (cards 100, 101)
**Seen:** the Highlight tool (H) draws a see-through rectangle. A real highlighter follows the hand.
**What others do [Best practice]:** Snagit "Highlighter" and Windows Snipping Tool / Ink "Highlighter" draw a
free-form stroke with a wide, flat tip; overlapping parts of one stroke do not get darker; text under the
stroke stays black (the colour is *multiplied* with the page, like real ink). Holding Shift draws a straight line.
**Plan:** a new `marker` mark that stores the stroke's points (data, no Qt; card 100), then the H tool becomes
the pen (card 101). Old box highlights in saved sessions still load, draw and can be selected and moved.
Shift keeps the "straight line" meaning it has in the line and arrow tools. **[Our choice]**

## 5. "Find sensitive data" asks to download every time (cards 93, 94, 95) - bug
**Seen:** clicking *Find sensitive data* shows "Set up text recognition". After *Download* nothing visible
happens, and the next click shows the same pop-up again.
**Cause (code, confirmed):**
1. `ocr_models.download()` saves the 12 `.whl` files into `%LOCALAPPDATA%\SnapDoc\ocr\1\` and stops.
   It never **unpacks** them. ADR 0004 says the files are "unzipped to" that folder, but no code does it.
2. `ocr.available()` puts that folder on `sys.path` and looks for the `rapidocr_onnxruntime` package.
   A folder of `.whl` files has no package folders in it, so the answer is always "not available".
3. So the pop-up comes back every time. On the second click `download()` sees the files are already there,
   returns at once, and the dialog closes as "succeeded"; the search then fails and only a status-bar
   message (gone after 8 s) says so. That is the "nothing came of it" the owner saw.
4. Why tests missed it: the tests use a fake engine (`ocr.set_engine`) and a fake downloader, so no test
   ever loads the real engine from the downloaded folder. No CI job runs the real pack on Windows.
5. Smaller: `ocr.default_models_dir()` reads `XDG_DATA_HOME` on Linux/macOS but `ocr_models.model_dir()` does
   not, so the two can point at different folders.
**Did it download?** Yes, most likely: the ~95 MB of `.whl` files should be in `%LOCALAPPDATA%\SnapDoc\ocr\1\`.
They are just never unpacked.
**Fix:** unpack after the checksum check, check "installed" by the unpacked marker (card 93); tell the tester
plainly what happened (card 94); a Windows CI job that downloads the real pack and reads text once (card 95).

## 6. Toolbar and options review (card 102)
Checked against `docs/UI_SPEC.md` Spec A (command bar) and Spec D (mark-up row).
- **Main toolbar - as designed.** Order Region, Full screen, Window, Repeat, Record, No delay ▾ | Import ...
  Export PDF ▾ (accent) ⋯ matches the spec: most-used left, one accent button, rare items in ⋯ **[Standard:
  Windows command bar primary/overflow]**.
- **Step-list header - as designed.** Icon-only buttons with tooltips and the same items in the right-click menu.
- **Mark-up row - as designed,** with one gap: *Find sensitive data* and *... on all steps* exist only inside the
  row's ⋯ menu. A privacy feature the owner looks for should be one click away. Card 102 adds a shield button
  next to Redact. **[Best practice: NN/g - don't hide key features in overflow menus]**
- Small, no card: "No delay" reads like a status; its tooltip already says it opens the delay menu. Revisit
  only if testers miss it.
