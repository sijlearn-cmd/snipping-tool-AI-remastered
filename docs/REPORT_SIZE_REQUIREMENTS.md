# SnapDoc report file size: requirements (Round 8)

- Status: accepted by the owner on 2026-12-07 (all four quality choices, Standard as the default, no pop-up).
  Written by the BA agent.
- Input: the owner's report "a 7-page report is about 10 MB".
- Output: requirements R1-R5 below and cards 58-62 on the [board](tasks/README.md#round-8-report-file-size-cards-58-62).

**Labels** (same as UI_SPEC.md): **[Standard]** = a published standard or the platform owner's official guidance.
**[Best practice]** = well-supported advice, not a rule. **[Our choice]** = a SnapDoc decision another team could
make differently. **Confirmed** = reproduced and measured in this session.

## 0. Summary

**Confirmed.** 7 realistic 2560 × 1440 screenshots (a web app with text and one photo-like area) export to
**13.2 MB (Word) and 20.3 MB (PDF)** today, so the owner's 10 MB for 7 pages is normal for current SnapDoc.

| # | Root cause | Where |
|---|---|---|
| 1 | Every screenshot is embedded at full screen resolution. On a ~6.5 in wide page a 2560 px image is ~390 pixels per inch (PPI); a page needs ~150-220 PPI, so about two thirds of the pixels add size and nothing visible | `imaging/render.py` `rendered_path` (unedited steps use the original file); `pdf_export.py` "full-res pixels embedded" |
| 2 | Lossless PNG is expensive for photos, gradients and Windows 11 blur (acrylic / mica) areas | `session.py` `save_image` (correct for the stored original; the export copy is the problem) |
| 3 | The PDF is **bigger than the screenshots**: 13.5 MB of PNGs became a 20.3 MB PDF, because ReportLab decodes each PNG and stores the raw pixels with plain Flate | `pdf_export.py` (`RLImage(images[i], ...)`) |
| 4 | The Auto-fit button (card 27) shrinks one step when pressed; most testers never press it | `gui/step_flow.py` |

## 1. Measurements (same 7 screenshots)

| Option | Word | PDF | Text |
|---|---|---|---|
| Today: full-size PNG | 13.2 MB | 20.3 MB | sharpest |
| A. Fit within 1600 px, PNG | 6.9 MB | 10.4 MB | same on paper |
| B. Full size, 256 colours (PNG palette) | 5.1 MB | 8.7 MB | same; faint banding in photo areas |
| C. Fit within 1600 px + 256 colours | **2.5 MB** | **4.3 MB** | same on paper; faint banding in photo areas |
| D. Fit within 1600 px + JPEG quality 85 | 1.7 MB | 2.3 MB | faint smudges around letters |

Picture of all five at print size, with a 4× zoom of C vs D:
[size-options-compared.png](design/report-size-evidence/size-options-compared.png).
Method: screenshots generated with Pillow (flat UI, ~40 lines of text, a 1100 × 700 noisy "photo"), exported
with `export_docx` / `export_pdf`, options applied to the files before export. Script: scratch, not committed.

## 2. How other tools do it (sources in §5)

- **Downsample at export to a target PPI** [Standard practice of the platform owners]: Word compresses pictures
  to a default of **220 ppi** (choices: High fidelity, 330, 220, 150, 96) under File → Options → Advanced.
  Acrobat's Standard optimizer setting downsamples colour images above 225 ppi to **150 ppi**.
- **Named choices, one default** [Best practice]: Word and Acrobat offer named presets, not raw numbers.
- **Keep the original, shrink the copy** [Best practice for evidence]: SnapDoc already stores lossless originals.
- **Show the cost of a choice** [Best practice]: Photoshop's Export As lists each file's size; Figma has Preview.
- **No pop-up per export** [Standard: Microsoft's Windows dialog guidance; NN/g]: ask "is this the right user
  interface?" first, prefer UI in context; use a split button for variations of a command when the next use is
  likely the same as the last; keep modal dialogs for important moments.
- **No drop-down inside the Save dialog**: Windows allows it (`IFileDialogCustomize::AddComboBox`), but Qt's
  `QFileDialog` does not expose it, so it would need Windows-only COM code and a different Mac path. Rejected.

## 3. Requirements

- **R1. Four image-quality choices** [Our choice, measured above]. Saved on `ReportSettings.image_quality`:

  | id | Label | What it does | Size (7 steps, Word) |
  |---|---|---|---|
  | `original` | Original | Every pixel, nothing changed (today's behaviour) | 13.2 MB |
  | `high` | High | Fits within 1600 × 2200 px, PNG, every colour | 6.9 MB |
  | `compact` | Full size, compact | Full size, PNG with 256 colours | 5.1 MB |
  | `standard` | Standard (recommended) | Fits within 1600 × 2200 px, PNG with 256 colours | 2.5 MB |

  1600 px ≈ 220-245 PPI across a 6.5-7 in content width (Word's default); 2200 px ≈ 220 PPI down a ~10 in
  page. Never enlarge. Shrink **after** marks and redaction are drawn, so marks stay crisp and redaction stays.
  No JPEG [Our choice]: the only option that visibly smudges text.
- **R2. Default `standard`** (owner's decision). Old session files without the key, and unknown values, load as
  `standard`. The CLI uses the same default.
- **R3. Which formats follow it**: Word, PDF and HTML. Markdown and JSON copy the original screenshots into their
  images folder, because other tools read them (owner's decision).
- **R4. Where the choice lives (no pop-up)**: an `Image quality` drop-down in the settings panel's Report box,
  and a `Quality` sub-menu in the Export split button's menu with an estimated size per choice ("≈ 2.5 MB").
  Both edit the same `ReportSettings` field (one source of truth).
- **R5. Feedback after export**: a status-bar message with the real size and choice
  (`Exported report.pdf, 2.4 MB (Standard)`). Above **20 MB** [Our choice; Outlook's default attachment limit is
  20 MB, Gmail's 25 MB], a non-blocking notice offers `Re-export at Standard` when the choice isn't Standard.
- **R6. PDF no bigger than needed**: the PDF should be at most ~1.3× the Word file for the same steps and choice
  (today 1.5-1.7×).
- **R7. Size budget test** [Best practice: "performance budgets" from web teams]: a test fails if a 7-step
  generated report at `standard` grows past 5 MB (Word) or 6 MB (PDF), so sizes can't creep back.

## 4. Cards

| Card | Covers | Depends on |
|---|---|---|
| [58 Image quality presets and shrink function](tasks/58-image-quality-presets.md) | R1, R2 | — |
| [59 Word, PDF and HTML use the image quality](tasks/59-exports-use-image-quality.md) | R3, R7 | 58 |
| [60 Image quality drop-down: settings panel and Export menu](tasks/60-image-quality-controls.md) | R4 | 58 |
| [61 File size after export, warning over 20 MB](tasks/61-export-size-feedback.md) | R5 | 59, 60 |
| [62 PDF: stop images growing](tasks/62-pdf-image-size.md) | R6 | 59 |

The owner approved four cards; the first was split in two (58, 59) to keep each card to ~4 files (card rule).

## 5. Sources

- Microsoft: [Reduce the file size of your Word documents](https://support.microsoft.com/word/reduce-the-file-size-of-your-word-documents),
  [Change the default resolution for inserting pictures in Office](https://support.microsoft.com/en-us/office/f4aca5b4-6332-48c6-9488-bf5e0094a7d2)
- Adobe: [Optimizing and reducing PDF file size](https://www.adobe.com/learn/acrobat/web/compress-pdf),
  [PDF Optimizer settings](https://helpx.adobe.com/acrobat/desktop/create-documents/optimize-pdfs/pdf-optimizer-settings.html),
  [Photoshop export settings](https://helpx.adobe.com/photoshop/desktop/save-and-export/export-files-to-different-formats/export-settings-and-export-location-preferences.html)
- Figma: [Export formats and settings](https://help.figma.com/hc/en-us/articles/13402894554519)
- Microsoft Windows guidelines: [Dialog boxes](https://learn.microsoft.com/en-ie/Windows/Win32/uxguide/win-dialog-box),
  [Command buttons (split buttons)](https://learn.microsoft.com/en-us/windows/win32/uxguide/ctrl-command-buttons),
  [IFileDialogCustomize::AddComboBox](https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-ifiledialogcustomize-addcombobox)
- NN/g: [Modal and nonmodal dialogs](https://nngroup.com/articles/modal-nonmodal-dialog/)
- TechSmith: [Screen capture resolution and printing](https://support.techsmith.com/hc/en-us/articles/203732438-Screen-Capture-Resolution-and-Printing)
- Email limits (approximate, from general knowledge, not re-checked this session): Outlook 20 MB, Gmail 25 MB.
