# Task cards

Each card is **one Claude Code session**: it names the few files to read, the files to change
(max ~4), checkable acceptance criteria, the tests to add and a ready-to-paste prompt.
[ROADMAP.md](../../ROADMAP.md) says *what* and *why*; these cards say *how*, in session-sized pieces.

**How to use:** pick the first unticked card below whose dependencies are done, open it, and
paste its prompt into a new session. Tick it here (and the roadmap item) when its PR is merged.

## Recommended order
| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [01 Zoom and pan in the preview](01-zoom-pan.md) | S | — | Modern UI |
| [x] done | [05 Ellipse, line and arrow marks](05-ellipse-line-arrow.md) | M | — | Annotate |
| [x] done | [06 Colour picker, recent colours, highlight colour, width](06-colour-width-picker.md) | S | 05 | Annotate |
| [x] done | [08 Blur / pixelate / black-out redaction](08-blur-redact.md) | S | 05 | Redact/blur |
| [x] done | [07 Numbered badge and text label](07-badge-and-text.md) | M | 06 | Annotate |
| [x] done | [09 Select, move and delete one mark](09-select-move-delete.md) | M | 07, 08 | Annotate |
| [x] done | [10 Restyle the selected mark](10-restyle-selected.md) | S | 06, 09 | Annotate |
| [x] done | [11 Undo / redo for marks](11-undo-redo-marks.md) | M | 09 | Annotate |
| [x] done | [16 Step status: data and editor](16-step-status-editor.md) | M | — | Step status and notes |
| [x] done | [17 Step status in reports + summary](17-step-status-export.md) | M | 16 | Step status and notes |
| [x] done | [02 Light/dark theme](02-light-dark-theme.md) | S | — | Modern UI |
| [x] done | [03 Icon toolbar](03-icon-toolbar.md) | S | 02 | Modern UI |
| [x] done | [04 Spacing, collapsible settings, empty state](04-layout-empty-state.md) | S | 02 | Modern UI |
| [x] done | [12 Active-window capture](12-active-window-capture.md) | S | — | Active-window capture |
| [x] done | [13 Repeat last region](13-repeat-last-region.md) | S | — | Faster capture |
| [x] done | [14 Copy step image to clipboard](14-copy-to-clipboard.md) | S | — | Faster capture |
| [x] done | [15 Non-destructive crop](15-crop-operation.md) | S | — | Faster capture |
| [x] done | [18 Environment details in the report](18-environment-info.md) | S | — | Core evidence |
| [x] done | [19 Caption from the window title](19-auto-caption-window-title.md) | S | 12 | Auto-capture on click |
| [x] done | [20 Click-location marker](20-click-marker.md) | S | — | Auto-capture on click |
| [x] done | [21 Auto-capture on each click](21-auto-capture-on-click.md) | M | 19, 20 | Auto-capture on click |
| [x] done | [22 HTML and Markdown export](22-html-markdown-export.md) | M | — | Export to HTML and JSON |
| [x] done | [23 One change-note file per card](23-change-note-files.md) | S | — | — (process) |
| [x] done | [24 Wire Select tool into the window](24-wire-select-tool.md) | S | 09 | Annotate |
| [x] done | [25 Remember tester, environment, header, footer](25-remember-report-settings.md) | S | — | Report settings |
| [x] done | [26 Duplicate a step; replace its image](26-duplicate-replace-step.md) | S | — | Faster capture |
| [x] done | [27 Auto-fit button](27-auto-fit-button.md) | S | — | Faster capture |

Why this order: annotation and step status finish the roadmap's Phase 1 (core evidence) first.
UI polish and the capture extras come next; recorder mode comes last because it builds on 12, 19 and 20.
Cards marked "—" can be done at any time, in parallel sessions if you like.

### Round 4: Report templates (cards 28-36)
Design: [ADR 0001](../adr/0001-report-layout-and-logo.md) (layout choices on `ReportSettings`, logo on the template).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [28 Report layout settings and logo lookup](28-report-layout-settings.md) | S | — | Report templates |
| [x] done | [29 Word: logo in header, cover page](29-word-logo-cover.md) | M | 28 | Report templates |
| [x] done | [30 PDF: logo in header, cover page](30-pdf-logo-cover.md) | M | 28 | Report templates |
| [x] done | [31 HTML: logo and linked contents](31-html-logo-contents.md) | S | 28 | Report templates |
| [x] done | [36 Settings panel: logo, cover, contents, per page](36-settings-layout-controls.md) | S | 28 | Report templates |
| [x] done | [32 Word: two screenshots per page](32-word-two-per-page.md) | M | 28, 29 | Report templates |
| [x] done | [33 PDF: two screenshots per page](33-pdf-two-per-page.md) | M | 28, 30 | Report templates |
| [x] done | [34 Word: table of contents](34-word-contents.md) | M | 28, 32 | Report templates |
| [x] done | [35 PDF: table of contents and bookmarks](35-pdf-contents.md) | S | 28, 33 | Report templates |

Why this order: 28 adds the shared fields and helpers once, so no later card touches `model.py`,
`templates.py` or `common.py`. After it, the work runs as two tracks that never share a file:
**Word** (`docx_export.py`, `docx_parts.py`, `test_export_docx.py`) 29 → 32 → 34, and
**PDF** (`pdf_export.py`, `pdf_parts.py`, `test_export_pdf.py`) 30 → 33 → 35.
31 (HTML) and 36 (settings panel) touch their own files and can run any time after 28.
Parallel waves: **28** alone → **29, 30, 31, 36** together → **32, 33** together → **34, 35** together.

### Round 5: JSON export (cards 37-39)
Design: [ADR 0002](../adr/0002-json-report-format.md) (schema version 1, images/ folder, marks as a count).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [37 JSON export (exporter only)](37-json-export.md) | S | — | Export to HTML and JSON |
| [x] done | [38 Export JSON button and save dialog](38-json-export-button.md) | S | 37 | Export to HTML and JSON |
| [x] done | [39 CLI: `--format` option](39-cli-format-option.md) | S | 37 | Export to HTML and JSON |

Why this order: 37 adds the exporter and registers it in `EXPORTERS`; 38 (GUI + User Guide) and 39
(CLI + README) only wire it up and share no file, so they run in parallel after 37.
Parallel waves: **37** alone → **38, 39** together.

### Round 6: UI revamp (cards 40-50)
Design: [UI spec](../UI_SPEC.md) (market research, measured audit, labelled sources) and
[ADR 0003](../adr/0003-ui-design-system.md) (Fluent 2 tokens, drawn icons, grouped command bar).
Picture: [mockup](../design/ui-revamp-light.png) ([dark](../design/ui-revamp-dark.png)).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [40 Design tokens: colours, corners, spacing, type scale](40-design-tokens.md) | M | — | UI revamp |
| [x] done | [41 Icon refresh: Fluent-style grid and new glyphs](41-icon-refresh.md) | M | — | UI revamp |
| [x] done | [42 Step list header and a fuller right-click menu](42-step-list-header.md) | S | 40, 41 | UI revamp |
| [x] done | [45 Mark-up bar: icon tools, letter keys, one grouped row](45-markup-bar.md) | M | 40, 41 | UI revamp |
| [x] done | [46 Colour names, palettes per tool, width presets (no Qt)](46-colour-names-presets.md) | S | 40 | UI revamp |
| [x] done | [48 Preview canvas, selection and region overlay follow the theme](48-theme-canvas-selection.md) | S | 40 | UI revamp |
| [x] done | [43 Command bar: groups, labels, More menu, capture options](43-command-bar.md) | M | 40, 41, 42 | UI revamp |
| [x] done | [47 Colour and width pop-overs that follow the tool](47-colour-width-popovers.md) | M | 45, 46 | UI revamp |
| [x] done | [44 Export split button (last used format)](44-export-split-button.md) | S | 43 | UI revamp |
| [x] done | [49 No hard-coded colours outside theme.py (guard test)](49-no-hardcoded-colours.md) | S | 42, 43, 45, 47, 48 | UI revamp |
| [x] done | [50 Docs for the new UI: User Guide, recipes, CLAUDE.md](50-ui-docs.md) | S | 40-49 | UI revamp |

Why this order: 40 (tokens) and 41 (icons) are the foundation every other card draws on, and they share no
file. 42 gives the step commands a new home *before* 43 removes them from the top bar, so no feature is ever
missing. 46 adds the colour data before 47 builds the pop-over on it. 49's guard test comes last because it
only passes once every card has removed its hard-coded colours. Cards 40-49 leave the docs to 50, so parallel
PRs never conflict in USER_GUIDE.md or CLAUDE.md.
Note: bug card 40 (smooth marks, done) uses the same number as revamp card 40 (design tokens); use the file
name to tell them apart (`40-smooth-marks.md` vs `40-design-tokens.md`).
Parallel waves (no shared files inside a wave): **40, 41** → **42, 45, 46, 48** → **43, 47** → **44, 49** → **50**.

### Round 7: UI fixes (cards 51-57)
Requirements: [UI fix requirements](../UI_FIX_REQUIREMENTS.md) (owner's 4 reported issues, root causes measured,
labelled sources). Pictures of today's app: [round7-evidence](../design/round7-evidence/).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [51 Settings panel: one always-visible collapse/expand button](51-settings-toggle-button.md) | S | — | — (bug) |
| [x] done | [52 Colour pop-over: solid background in both themes](52-colour-popover-solid.md) | S | — | — (bug) |
| [x] done | [53 Window keeps its place, size and state after a capture](53-window-keeps-place.md) | S | — | — (bug) |
| [x] done | [57 UI render script: pictures of the real window for UI PRs](57-render-ui-script.md) | S | — | — (process) |
| [x] done | [54 Theme: flat buttons, menu chevrons, check-box tick, 1 px dividers](54-theme-flat-buttons.md) | M | 57 (pictures) | UI revamp (fixes) |
| [x] done | [55 Step list and editor: compact rows, 2-line captions, icons follow the theme](55-compact-step-list.md) | M | 57 (pictures) | UI revamp (fixes) |
| [x] done | [56 Settings panel: three boxes, labels above fields](56-settings-three-boxes.md) | M | 51, 57 (pictures) | UI revamp (fixes) |

Why this order: 51-53 fix bugs that hurt every session, so they go first. 57 runs beside them so that 54-56 can attach
before/after pictures for the owner to compare with the mockup (Round 6's gap). 56 rebuilds the same file as 51, so it waits.
Parallel waves (no shared files inside a wave): **51, 52, 53, 57** → **54, 55, 56**.

### Round 8: Report file size (cards 58-62)
Requirements: [Report size requirements](../REPORT_SIZE_REQUIREMENTS.md) (owner's report: 7 pages ≈ 10 MB; measured 13.2 MB Word /
20.3 MB PDF; owner chose four quality choices, Standard as default, no pop-up). Picture of the options:
[size-options-compared.png](../design/report-size-evidence/size-options-compared.png).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [58 Image quality presets and shrink function](58-image-quality-presets.md) | S | — | — (bug: report file size) |
| [x] done | [59 Word, PDF and HTML use the image quality](59-exports-use-image-quality.md) | S | 58 | — (bug: report file size) |
| [x] done | [60 Image quality drop-down: settings panel and Export menu](60-image-quality-controls.md) | M | 58 | — (bug: report file size) |
| [x] done | [61 File size after export, warning over 20 MB](61-export-size-feedback.md) | S | 59, 60 | — (bug: report file size) |
| [x] done | [62 PDF: stop images growing](62-pdf-image-size.md) | S | 59 | — (bug: report file size) |

Why this order: 58 adds the choices as data and a pure function, so 59 (exporters) and 60 (controls) can run side by side.
61 needs both (the real size and the controls). 62 changes `pdf_export.py`, which 59 also touches, so it waits for 59.
Parallel waves (no shared files inside a wave): **58** → **59, 60** → **61, 62**.

### Round 9: Privacy and text (cards 63-72)
Requirements: [ShareX gap analysis](../SHAREX_GAP_ANALYSIS.md) §4 G4 (local text recognition and one-click sensitive-data
redaction). Owner's answers (2026-12-09, §8): optional downloads OK; privacy round first.

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [63 ADR 0004: local OCR engine and download](63-adr-local-ocr.md) | M | — | — (Round 9: privacy and text) |
| [x] done | [64 Sensitive-data finder (no UI)](64-sensitive-data-finder.md) | M | — | — (Round 9: privacy and text) |
| [x] done | [65 Redaction review model (no UI)](65-redaction-review-model.md) | S | 64 | — (Round 9: privacy and text) |
| [x] done | [66 OCR engine module](66-ocr-engine-module.md) | M | 63 | — (Round 9: privacy and text) |
| [x] done | [67 Download the OCR files with a checksum](67-ocr-model-download.md) | S | 63 | — (Round 9: privacy and text) |
| [x] done | [68 "Find sensitive data" in the editor](68-find-sensitive-data.md) | M | 64, 65, 66 | — (Round 9: privacy and text) |
| [x] done | [69 Offer the OCR download when it's missing](69-ocr-setup-prompt.md) | S | 67, 68 | — (Round 9: privacy and text) |
| [x] done | [70 Copy the text from a step](70-copy-text.md) | S | 66, 69 | — (Round 9: privacy and text) |
| [x] done | [71 Find sensitive data on every step at once](71-sensitive-data-all-steps.md) | M | 68, 69 | — (Round 9: privacy and text) |
| [x] done | [72 Docs for text recognition and sensitive data](72-privacy-docs.md) | S | 70, 71 | — (Round 9: privacy and text) |
| [x] done | [73 Wire the all-steps sensitive-data search](73-wire-all-steps-search.md) | S | 71, 69 | — (Round 9 follow-up: card 71 gap) |

Why this order: 63 decides the engine and the download (an ADR), while 64 builds the finder as pure logic that needs no
engine. 65 (review model) needs 64's `Finding`; 66 (engine) and 67 (download) need the ADR. 68 joins them in the editor;
69 adds the download prompt to 68's flow; 70 (copy text) and 71 (all steps) both use 69's prompt but touch different files.
72 writes the docs last. If the ADR ships everything in the installer, 67 is "not needed" and 69 shrinks (see the cards).
Parallel waves (no shared files inside a wave): **63, 64** → **65, 66, 67** → **68** → **69** → **70, 71** → **72**.
Follow-up: 73 connects card 71's all-steps search to the document and step list (it was built but not wired).
Merging: the orchestrator may merge card PRs (CLAUDE.md), except that 63 waits for the owner if its PR starts with
"Owner decision needed".

### Round 10: Modern feel (cards 74-91)
Requirements: [ShareX gap analysis](../SHAREX_GAP_ANALYSIS.md) §4 G1 (custom hotkeys with a clash check), G2 (quick card after
capture, mini mode) and §5 U1-U8 (modern UI fixes). Owner's answers (2026-12-09, §8): keep the F-keys as the default, with presets
and a conflict check; move most report settings into the Export dialog; privacy round first (done in Round 9).
U3 (blank strip when the settings panel folds) has no card of its own: card 82 removes the panel, which removes the strip.
U9 is G2 (cards 86-88).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [74 Hotkey bindings, presets and a clash check (no Qt)](74-hotkey-bindings.md) | S | — | Modern feel (G1) |
| [x] done | [75 ADR 0005: system hotkeys on Windows](75-adr-system-hotkeys.md) | S | — | Modern feel (G1) |
| [x] done | [76 Windows system hotkeys module](76-windows-system-hotkeys.md) | M | 74, 75 | Modern feel (G1) |
| [x] done | [77 Capture and record use the saved hotkeys](77-flows-use-saved-hotkeys.md) | M | 74, 76 | Modern feel (G1) |
| [x] done | [78 Shortcuts dialog: change keys, presets, clash warning](78-shortcuts-dialog.md) | M | 77 | Modern feel (G1) |
| [x] done | [79 Report form as flat setting cards](79-report-form-cards.md) | M | — | Modern feel (U4; groundwork for U2) |
| [x] done | [80 Export dialog with a page sketch](80-export-dialog.md) | M | 79 | Modern feel (U2) |
| [x] done | [81 Export opens the Export dialog](81-export-opens-dialog.md) | S | 80 | Modern feel (U2) |
| [x] done | [82 Header strip replaces the settings panel](82-header-strip.md) | M | 79, 81 | Modern feel (U2, U3) |
| [x] done | [83 Step heading, growing caption and result chip](83-step-card-header.md) | M | — | Modern feel (U5, U6) |
| [x] done | [84 Result colour on the step-list rows](84-status-row-edge.md) | S | — | Modern feel (U6) |
| [x] done | [85 Toolbar shows icons when labels don't fit](85-toolbar-fit.md) | S | — | Modern feel (U1) |
| [x] done | [86 Quick card after each capture](86-quick-card.md) | M | — | Modern feel (G2) |
| [x] done | [87 Give focus back to the app under test](87-quick-card-focus.md) | S | 86 | Modern feel (G2) |
| [x] done | [88 Mini mode: a slim floating capture bar](88-mini-mode.md) | M | — | Modern feel (G2) |
| [x] done | [89 Mica backdrop on Windows 11](89-mica-backdrop.md) | S | — | Modern feel (U7) |
| [x] done | [90 First-run tips strip](90-first-run-tips.md) | S | 83, 74 | Modern feel (U8) |
| [x] done | [91 Docs for Round 10 (modern feel)](91-modern-feel-docs.md) | S | 74-90 | Modern feel (all of Round 10) |

Why this order: 74 (hotkey table, pure logic) and 75 (ADR: how Windows holds the keys) come first because three hotkey cards
build on them; 76 follows the ADR, 77 moves both capture flows onto the saved keys, and 78 gives testers the Shortcuts dialog last.
The settings move goes 79 (lift the form out of the panel, flat cards) → 80 (Export dialog and page sketch, not wired) → 81
(Export opens it) → 82 (header strip, panel deleted), so the app works after every merge. 83 splits the over-long
`step_editor.py` while it adds the step heading, so 90 (tips in the editor) waits for it. `main_window.py` is changed by 88, 86,
81, 78 and 82, so each sits in a different wave. Waves hold at most 4 cards, so the markdown board stays enough (the playbook's
move-to-Issues trigger is about 5+ agents at once). 91 writes the docs last.
Parallel waves (no shared files inside a wave): **74, 75, 79, 88** → **76, 80, 83, 86** → **77, 81, 84, 87** → **78, 85, 89, 90**
→ **82** → **91**.
Dependencies: 74 + 75 → 76; 74 + 76 → 77 → 78; 79 → 80 → 81 → 82; 86 → 87; 83 + 74 → 90; 84, 85, 88, 89 need nothing; all → 91.
(Kept here, not in the dependency list below, so this PR doesn't clash with card 73's PR #102 on the same lines.)
Merging: the orchestrator may merge card PRs (CLAUDE.md), except that 75 waits for the owner if its PR starts with
"Owner decision needed".

### Round 11: Owner feedback (cards 92-103)
Requirements: [owner feedback review, 2026-12-10](../OWNER_FEEDBACK_2026-12-10.md) (six points from testing 0.3.0 as a customer).
Card 93 is a **bug**: the OCR download is never unpacked, so *Find sensitive data* asks to download every time.
Owner decision (2026-12-10): the theme and template are called "Navy and sky".

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [92 Export dialog has room for every control](92-export-dialog-fit.md) | S | — | Owner feedback (1) |
| [x] done | [93 Unpack the text-recognition pack (bug)](93-ocr-pack-unpack.md) | M | — | Owner feedback (5) |
| [x] done | [94 Text-recognition setup says clearly what happened](94-ocr-setup-feedback.md) | S | 93 | Owner feedback (5) |
| [x] done | [95 Windows build checks the real OCR pack runs](95-ocr-pack-ci-check.md) | S | 93 | Owner feedback (5) |
| [x] done | [96 "Navy and sky" app theme](96-corporate-blue-theme.md) | S | — | Owner feedback (2) |
| [x] done | [97 "Navy and sky" report template](97-corporate-blue-report.md) | S | — | Owner feedback (2) |
| [x] done | [98 "Fit" never enlarges a small screenshot](98-fit-no-upscale.md) | S | — | Owner feedback (3) |
| [x] done | [99 Header fields and first-run tips sized to content](99-compact-header-tips.md) | S | — | Owner feedback (3) |
| [x] done | [100 Free-form highlighter stroke (mark, no Qt)](100-marker-stroke-mark.md) | M | — | Owner feedback (4) |
| [x] done | [101 Highlighter pen tool in the editor](101-highlighter-pen-tool.md) | M | 100 | Owner feedback (4) |
| [x] done | [102 Find sensitive data button on the mark-up row](102-find-sensitive-button.md) | S | 94, 104 | Owner feedback (6) |
| [x] done | [104 Text-recognition pack that fails to load opens the setup dialog](104-ocr-load-failure.md) | S | 94 | Owner feedback (5), card 94 gap |
| [x] done | [105 Width menu sets the right width on a highlighter stroke](105-highlighter-width-menu.md) | S | 101 | Owner feedback (4), card 101 gap |
| [x] done | [103 Docs for Round 11](103-round11-docs.md) | S | 92-102, 104, 105 | Owner feedback (all) |

Why this order: the bug (93) goes first because a privacy feature that never works is worse than any polish; 94 and 95
build on its unpack step. 100 (the mark, pure logic) comes before 101 (the pen tool). 102 waits for 94 so the new button
never leads into the old download loop. 101 and 102 both touch UI_SPEC §7, so they sit in different waves.
Parallel waves (no shared files inside a wave): **92, 93, 98, 100** → **94, 95, 96, 97** → **99, 101** → **104, 105** → **102** → **103**.
Dependencies: 93 → 94, 95; 94 → 104 → 102; 100 → 101 → 105; all → 103. (104 and 105 were added after waves 2 and 3 found gaps in cards 94 and 101; 102 waits for 104 because both change `redaction_flow.py`.)

### Round 12: Makeover and smart captions (cards 106-116)
Requirements: [makeover and smart captions, 2026-12-12](../UI_MAKEOVER_2026-12-12.md). Design decision:
[ADR 0006](../adr/0006-captions-from-ui-automation.md) (proposed; merging this round's grooming PR accepts it).
Owner decisions (2026-12-12): design **Option A "Focused studio" + Option C's one-click results**; captions come from
the clicked control and **the page title is no longer used**.

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [106 One "New capture" button with a mode menu](106-new-capture-button.md) | M | — | Makeover |
| [x] done | [107 Pass / Fail / Blocked buttons on every step row](107-step-row-results.md) | M | — | Makeover |
| [x] done | [109 Caption wording for a clicked control (no Qt)](109-click-caption-wording.md) | S | — | Smarter capture (G3) |
| [x] done | [112 Remember where a caption came from](112-caption-source-data.md) | S | — | Smarter capture (G3) |
| [x] done | [108 Step details panel on the right](108-step-details-panel.md) | M | — (after 106) | Makeover |
| [x] done | [110 Read the clicked or focused control on Windows](110-read-clicked-control.md) | M | 109 | Smarter capture (G3) |
| [x] done | [111 Windows build ships the UI Automation wrapper](111-package-ui-automation.md) | S | 110 | Smarter capture (G3) |
| [x] done | [113 Recorder steps captioned from the clicked control](113-recorder-smart-captions.md) | M | 109, 110, 112 | Smarter capture (G3) |
| [x] done | [114 Hotkey captures captioned from the focused control](114-hotkey-smart-captions.md) | M | 109, 110, 112 | Smarter capture (G3) |
| [x] done | [115 "Written from your click" and an on/off switch](115-caption-source-panel.md) | S | 108, 112 | Smarter capture (G3) |
| [x] done | [116 Docs for Round 12](116-round12-docs.md) | S | 106-115 | Makeover, Smarter capture |

Why this order: the pure-logic cards (109, 112) and the two makeover cards with no shared files (106, 107) go first.
108 waits one wave because it also changes `main_window.py` (106). 110 is the risky Windows piece, so it lands early;
**the owner runs `python scripts/uia_probe.py` on Windows once 110 is merged** (see its card), and 113-114 start only
if the probe shows control names. 115 waits for the details panel (108).
Parallel waves (no shared files inside a wave): **106, 107, 109, 112** → **108, 110** → owner probe → **111, 113, 114**
→ **115** → **116**.
Dependencies: 109 → 110 → 111; 109 + 110 + 112 → 113, 114; 106 → 108 (same file); 108 + 112 → 115; all → 116.

### Round 13: Evidence bugs (cards 117-121)
Found by running the app and exporting real reports on 2026-12-28 (version 0.3.0). Each one can damage or lose test
evidence, so they come before new features.

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [117 The quick card never appears in a screenshot](117-quick-card-not-in-capture.md) | S | — | — (bug) |
| [x] done | [119 HTML and Markdown reports show each step's result and notes](119-html-markdown-results.md) | S | — | — (bug) |
| [x] done | [121 Long notes never break a Word or PDF report](121-long-notes-export.md) | M | — | — (bug) |
| [x] done | [118 The quick card never loses a caption](118-quick-card-keeps-captions.md) | S | 117 | — (bug) |
| [x] done | [120 Each Markdown / JSON report gets its own images folder](120-report-own-images-folder.md) | M | 119 | — (bug) |

Parallel waves (no shared files inside a wave): **117, 119, 121** → **118, 120**.
Dependencies: 117 → 118 (same file); 119 → 120 (same file). Card 120 changes the folder named in
[ADR 0002](../adr/0002-json-report-format.md): the owner accepts that by merging it.

### Round 14: Evidence safety and everyday fixes (cards 122-131)
Input: [live app check, 2026-12-28](../APP_CHECK_2026-12-28.md) (bugs B1-B8 and improvements 1, 2, 4).

| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [122 A missing screenshot never deletes its caption and notes](122-missing-screenshot-keeps-step.md) | M | — | — |
| [x] done | [124 A failed capture never leaves SnapDoc hidden](124-capture-error-restores-window.md) | S | — | — |
| [x] done | [127 Long PDF headers and footers stay on the page](127-pdf-long-header-footer.md) | S | — | — |
| [x] done | [131 ADR 0007: PDF text in any language](131-adr-pdf-fonts.md) | S | — | — |
| [x] done | [123 Replacing a screenshot clears a crop that no longer fits](123-replace-image-clears-crop.md) | S | 122 | — |
| [x] done | [125 A screenshot deleted while open raises no errors](125-missing-file-while-open.md) | S | 122 | — |
| [x] done | [126 The Blocked button is never cut off](126-blocked-button-fits.md) | S | — | — |
| [x] done | [130 Better sensitive-data search](130-better-sensitive-search.md) | M | — | — |
| [x] done | [128 Undo deleting a step](128-undo-delete-step.md) | M | 123, 125, 126 | — |
| [x] done | [129 Multi-line Expected and Actual boxes](129-multiline-notes.md) | S | — | — |
| [x] done | [133 PDF text in any language](133-pdf-any-language.md) | M | 127, 131 | — (bug) |
| [x] done | [134 Export warns when steps with a missing screenshot are left out](134-export-warns-missing-screenshots.md) | S | 122 | — |

Parallel waves (no shared files inside a wave): **122, 124, 127, 131** → **123, 125, 126, 130** → **128, 129, 133, 134**.
Why this order: the bugs that destroy evidence or lock up the app go first. 128 waits because it shares files with
123, 125 and 126. 131 only decides the PDF font approach; the fix is card 133.
Left for Round 15: paste / drag-and-drop images, faster step list, undo for crop, the two smaller observations.

### Bugs
| | Card | Size | Depends on | Roadmap item |
|---|---|---|---|---|
| [x] done | [40 Smooth (anti-aliased) lines, arrows and circles](40-smooth-marks.md) | S | — | — (bug: jagged marks in preview and exports) |
| [x] done | [132 A PDF never shows one screenshot in place of another](132-pdf-same-layout-pictures.md) | S | — (before 127: same files) | — (bug: wrong evidence in PDF reports) |

## Dependency list
- **Marks:** 05 → 06 → 07 → 09 (also needs 08) → 10 (also needs 06), 11.
- **Redaction:** 05 → 08.
- **Step status:** 16 → 17.
- **UI:** 02 → 03 and 02 → 04. 01 is independent.
- **Recorder:** 12 → 19; 19 + 20 → 21.
- **Report templates:** 28 → 29 → 32 → 34 (Word); 28 → 30 → 33 → 35 (PDF); 28 → 31; 28 → 36.
- **JSON export:** 37 → 38 (GUI); 37 → 39 (CLI).
- **UI revamp:** 40 + 41 → 42 → 43 → 44; 40 + 41 → 45; 40 → 46; 45 + 46 → 47; 40 → 48; 42, 43, 45, 47, 48 → 49; all → 50.
- **UI fixes:** 51 → 56; 57 → 54, 55, 56 (pictures for review only); 52 and 53 independent.
- **Report file size:** 58 → 59 → 62; 58 → 60; 59 + 60 → 61.
- **Privacy and text:** 64 → 65; 63 → 66, 67; 64 + 65 + 66 → 68; 67 + 68 → 69; 69 → 70, 71; 70 + 71 → 72; 69 + 71 → 73.

## Already done by PR #1 (0.3.0), so there are no cards for these
- pytest suite (120 tests incl. offscreen GUI), ruff, mypy, CI: *was "add pytest + characterization tests"*
- `src/snapdoc` package, `Document` model, `session.py` (format v2, backup), `gui/` panels:
  *was "move session into core" and "split app.py into gui modules"*
- Annotation/operation registries, non-destructive rendering at export, Box + Highlight tools, Clear marks:
  *was "annotation model", "render + burn-in on export", and the rectangle/highlighter parts of the shape cards*

## Rules for every card
- Notes go to `changes/<card>.md` (see `changes/README.md`), not into CHANGELOG.md, LEARNING.md or this board;
  the manager session ticks the board and runs `python scripts/fold_changes.py` after a round.
- Logic outside `gui/` with tests; `gui/` only wires (design rules in `docs/ARCHITECTURE.md`).
- Screenshots are never modified; marks and operations are data applied at export.
- Split files by job. Hard limit 1000 lines (Pylint's default, an industry standard). `main_window.py` only wires:
  put handlers in the `gui/*_flow.py` module for that job (capture, step edits, export, …).
- Anything bigger than **M** gets split into a new card before work starts.
