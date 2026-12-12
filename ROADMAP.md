# SnapDoc roadmap

One item per session, top to bottom unless the owner names a different one. Items marked
*Task cards* are split into session-sized cards in [docs/tasks/](docs/tasks/README.md): do one card per session.
Size: **S** = a few hours, **M** = about a day, **L** = several days.

## Done
- [x] Foundation: package layout, DPI-correct region capture, autosave with backup, clear OS
  permission errors, tests, CI, PyInstaller spec, CLAUDE.md / LEARNING.md
- [x] Windows installer + portable zip built and smoke-tested by CI (`build-windows.yml`)
- [x] Extensible framework (0.3.0): Document model, non-destructive edits registry, report
  templates as data, GUI split into panels, toolbar as data, mypy + format checks, CI matrix.
  See `docs/ARCHITECTURE.md` for how to add buttons, tools, operations and templates.

## Phase 1 - Core evidence
- [x] **Annotate: arrow, text; select/move/delete one mark; undo** (M)
  *Task cards:* Cards [05](docs/tasks/05-ellipse-line-arrow.md), [06](docs/tasks/06-colour-width-picker.md), [07](docs/tasks/07-badge-and-text.md), [09](docs/tasks/09-select-move-delete.md), [10](docs/tasks/10-restyle-selected.md), [11](docs/tasks/11-undo-redo-marks.md).
  Mark what matters on a screenshot. *Why:* reviewers shouldn't have to hunt for the button or error
  the step is about. *Done so far:* Highlight and Box tools, Clear marks (0.3.0); Ellipse, Line, Arrow (card 05); colour swatches, recent colours, highlight colour and width (card 06). Recipe: ARCHITECTURE.md.
- [x] **Redact/blur sensitive data** (M)
  *Task cards:* Card [08](docs/tasks/08-blur-redact.md).
  Black out or blur passwords, personal data, tokens. *Why:* evidence often goes to people who
  must not see customer or credential data; needed for GDPR/compliance.
- [x] **Step status and notes** (M)
  *Task cards:* Cards [16](docs/tasks/16-step-status-editor.md) (done: data and editor), [17](docs/tasks/17-step-status-export.md) (done: in reports).
  Pass/Fail/Blocked per step, expected vs actual result, test case ID, and a results summary table
  in the report. *Why:* turns a picture book into real test evidence a lead can sign off quickly.
- [x] **Report templates: logo, cover page, 2 screenshots per page, table of contents** (M)
  *Task cards:* Cards [28](docs/tasks/28-report-layout-settings.md) (data), [29](docs/tasks/29-word-logo-cover.md), [30](docs/tasks/30-pdf-logo-cover.md), [31](docs/tasks/31-html-logo-contents.md), [32](docs/tasks/32-word-two-per-page.md), [33](docs/tasks/33-pdf-two-per-page.md), [34](docs/tasks/34-word-contents.md), [35](docs/tasks/35-pdf-contents.md), [36](docs/tasks/36-settings-layout-controls.md) (settings panel). Design: [ADR 0001](docs/adr/0001-report-layout-and-logo.md).
  *Why:* teams need reports that match company branding and fewer pages for long runs.
  *Done so far:* template system, A4/Letter, portrait/landscape, margins, colours, JSON user templates (0.3.0).
- [x] **Remember tester, environment, header and footer between sessions** (S)
  *Why:* testers retype the same details every run (today only new sessions in the same app run
  keep them).

## Phase 1b - Modern UI and small capture wins
- [x] **Zoom and pan the preview** (S): card [01](docs/tasks/01-zoom-pan.md)
- [x] **Light/dark theme, icon toolbar, collapsible settings, empty state** (S×3):
  cards [02](docs/tasks/02-light-dark-theme.md) ✓ theme done, [03](docs/tasks/03-icon-toolbar.md) ✓ icons done, [04](docs/tasks/04-layout-empty-state.md)
- [x] **Repeat last region, copy to clipboard, crop** (S×3):
  cards [13](docs/tasks/13-repeat-last-region.md), [14](docs/tasks/14-copy-to-clipboard.md), [15](docs/tasks/15-crop-operation.md)
- [x] **Environment details (OS, screens, version) in the report** (S): card [18](docs/tasks/18-environment-info.md)

## Phase 2 - Faster capture
- [x] **Auto-capture on click** (L)
  *Task cards:* Cards [19](docs/tasks/19-auto-caption-window-title.md), [20](docs/tasks/20-click-marker.md), [21](docs/tasks/21-auto-capture-on-click.md).
  Like the retired Windows Steps Recorder: a screenshot on each mouse click, the click point
  highlighted, and an automatic step title from the window name. *Why:* fastest way to document a
  flow; Steps Recorder users need a replacement.
- [ ] **Active-window capture and scrolling capture** (M/L)
  *Task cards:* Card [12](docs/tasks/12-active-window-capture.md) (active window: done, F11 on Windows; scrolling capture: no card yet).
  *Why:* cleaner shots without the rest of the desktop; long pages in one image.
- [x] **"Auto-fit" button: shrink big screenshots to a set width** (S)
  The `Resize` operation exists (0.3.0); only the button is missing. *Why:* smaller files to email.
- [x] **Duplicate a step; replace a step's image** (S)
  *Why:* fix a bad capture without losing the caption, notes and position.

## Phase 3 - More export formats
- [x] **Export to HTML and JSON as well as Word/PDF** (M)
  *Task cards:* Card [22](docs/tasks/22-html-markdown-export.md) (HTML + Markdown: done); JSON: cards [37](docs/tasks/37-json-export.md) (exporter), [38](docs/tasks/38-json-export-button.md) (button), [39](docs/tasks/39-cli-format-option.md) (CLI `--format`). Design: [ADR 0002](docs/adr/0002-json-report-format.md).
  *Done so far:* HTML (one self-contained file) and Markdown (+ images/ folder) export. JSON still to do.
  *Why:* HTML for sharing in a browser/wiki; JSON for other tools and automation.

## Phase 3b - UI revamp (compete on look and feel)
- [x] **Modern Windows 11 look: grouped command bar, design tokens, icon tools with letter keys, colour pop-over** (L)
  *Task cards:* Cards [40](docs/tasks/40-design-tokens.md)-[50](docs/tasks/50-ui-docs.md) (Round 6). Spec: [docs/UI_SPEC.md](docs/UI_SPEC.md);
  design: [ADR 0003](docs/adr/0003-ui-design-system.md); picture: [mockup](docs/design/ui-revamp-light.png).
  *Why:* features now match or beat Snagit, Snipping Tool and Greenshot, but the window still looks like a
  developer tool (24 toolbar buttons, text-only tools, tiny swatches, 4 WCAG contrast failures). Testers judge
  a tool in the first minute.

## Phase 4 - Compliance and extras
- [ ] **Audit info** (M)
  A SHA-256 hash of each image and of the report, plus a signer/approver block. *Why:* regulated
  teams (pharma, finance) must prove evidence wasn't altered and who approved it.
- [ ] **Short screen recordings (GIF/MP4) per step** (L)
  *Why:* some bugs (animations, timing) can't be shown in one still image.
- [ ] **Optional AI-written step descriptions** (M)
  Suggest a caption from the screenshot. *Why:* saves typing on long runs; must stay opt-in
  because screenshots may contain sensitive data.

## Phase 5 - Compete with ShareX 22 (gap analysis, 2026-12-09)
Research, ranked gaps and the owner's answers: [docs/SHAREX_GAP_ANALYSIS.md](docs/SHAREX_GAP_ANALYSIS.md).
- [x] **Privacy and text: local text recognition, find and redact sensitive data, copy text** (L)
  *Task cards:* Cards [63](docs/tasks/63-adr-local-ocr.md)-[72](docs/tasks/72-privacy-docs.md) (Round 9).
  *Why:* evidence goes to people who must not see customer data or secrets; Snagit and Snipping Tool now find them
  automatically. SnapDoc does it on the PC, proposes, and lets the tester decide.
- [x] **Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes** (L)
  *Why:* the window still looks like a form; F-keys also trigger the app under test. Gap analysis G1, G2, U1-U8.
- [ ] **Makeover: one New capture button, results on every step row, step details panel** (M)
  *Task cards:* Cards [106](docs/tasks/106-new-capture-button.md)-[108](docs/tasks/108-step-details-panel.md), [116](docs/tasks/116-round12-docs.md) (Round 12).
  *Why:* the owner found the window hard to use; toolbar labels are cut off and marking results takes a click per step.
  Requirements: [docs/UI_MAKEOVER_2026-12-12.md](docs/UI_MAKEOVER_2026-12-12.md).
- [ ] **Smarter capture: click captions from UI Automation, magnifier, snap to window or control, mouse pointer** (L)
  *Why:* recorder captions are weaker than the retired Steps Recorder's. Gap analysis G3, G5.
  *Task cards (click captions, G3):* Cards [109](docs/tasks/109-click-caption-wording.md)-[115](docs/tasks/115-caption-source-panel.md) (Round 12);
  decision in [ADR 0006](docs/adr/0006-captions-from-ui-automation.md). Magnifier, snapping and pointer (G5) stay open.
- [ ] **Motion: step clips (MP4/GIF) and instant replay of the last 30 s** (L) - replaces the Phase 4 recording item.
  *Why:* timing bugs need video; instant replay catches a bug after it happened. Gap analysis G6.
- [ ] **Long pages and proof: scrolling capture, before/after compare, more marks, pin, ruler** (L)
  *Why:* gap analysis G7-G12 (evidence hash stays in Phase 4 "Audit info").

## Ideas / not now
- **Out of scope (owner, 2026-12-02):** built-in Jira / Azure DevOps upload, and a Playwright hook (reports
  from automated-test screenshots). SnapDoc is a capture-and-report tool; teams attach the exported file
  themselves, or read the JSON export with their own scripts. The existing `snapdoc-report` folder CLI stays.
- Word watermark is hidden behind full-width screenshots (Word draws body images over header
  shapes). Option: a "watermark" image operation applied at export. (S)
- Template editor inside the app (today: JSON files). (M)
- Region selection across two monitors (today it stays inside one screen). (M)
- Undo/redo for delete and reorder; a "Trash" to restore deleted steps (files are kept on disk). (M)
- Smaller Windows build: exclude unused Qt libraries from the PyInstaller output (~220 MB now). (S)
- Code-sign the installer (removes the "Windows protected your PC" warning); auto-update check. (M)
- In-app "Open Word report" fallback: if no app opens .docx, offer to open the PDF instead. (S)
- Wayland support via the xdg-desktop-portal Screenshot API. (L)
- Searchable session browser (open past sessions by title/date). (M)
- UI ideas left out of Round 6 (UI_SPEC §9): customisable toolbar and Quick Styles (Snagit), following the
  Windows accent colour, bundled Fluent System Icons if the drawn icons look weak. (M each)
