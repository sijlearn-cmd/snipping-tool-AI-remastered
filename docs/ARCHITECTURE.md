# SnapDoc architecture

How the code is organised, and step-by-step recipes for the most common changes.
Each recipe lists the only files you need to open.

## Layers

```mermaid
flowchart TB
  subgraph GUI["gui/  (PySide6 — the only layer that imports Qt)"]
    MW[main_window.py<br/>wires panels together]
    ACT[actions.py<br/>toolbar as data]
    CAP[capture_flow.py]
    SL[step_list.py]
    ED[step_editor.py + preview.py + tools.py]
    SP[settings_panel.py]
    SC[session_controller.py]
    EF[export_flow.py]
  end
  subgraph CORE["Core (no Qt, fully unit-tested)"]
    DOC[document.py<br/>steps + settings, all edits]
    MOD[model.py<br/>Step, ReportSettings]
    SES[session.py<br/>save/load session.json]
    IMG[imaging/<br/>annotations, operations, render]
    EXP[export/<br/>docx, pdf, templates]
    CAPT[capture.py + geometry.py]
  end
  MW --> ACT & CAP & SL & ED & SP & SC & EF
  SC --> DOC
  EF --> EXP
  CAP --> CAPT
  DOC --> SES --> MOD
  DOC --> IMG
  EXP --> IMG
```

Rules:
1. **Only `gui/` imports Qt.** Everything else runs in scripts, CI and tests without a screen
   (enforced by `tests/test_architecture.py`).
2. **The GUI never edits data directly.** Panels emit signals; a `gui/*_flow.py` module (e.g.
   `step_flow.py`) calls a `Document` method; panels are refreshed; the session autosaves.
3. **Edits are data, not pixels.** Screenshots are never modified. Annotations (box, highlight…)
   and operations (resize…) are stored on the `Step` and applied at export
   (`imaging/render.py`). Everything stays editable.
4. **Looks are data, not code.** Page size, orientation, margins, colours and fonts come from a
   `ReportTemplate` (`export/templates.py`). Exporters contain no layout numbers of their own.
5. **One job per file.** When a file grows, split it by job (like `gui/step_flow.py` out of
   `main_window.py`), not by squeezing lines. `tests/test_architecture.py` fails above 1000 lines
   (Pylint's default `too-many-lines`, an industry standard) and warns above 300 (this project's own
   guideline, because small files are cheaper for an AI agent to read; not an industry standard).

## Data flow of one capture

1. `CaptureFlow` hides the window, grabs the screen (`capture.py`), emits `captured(image)`.
2. `MainWindow.add_image` → `Document.add_image` saves a lossless PNG and appends a `Step`.
3. `StepListPanel.set_steps` shows it; `SessionController.save` writes `session.json`.
4. On export, `export_flow.run_export` → `export.export(kind, …, template)` →
   `prepared_images` renders edited steps → the docx or pdf builder lays out pages from the template.

## Recipes

### Add a toolbar button
Files: `gui/main_window.py` (+ its test in `tests/test_gui.py`)
1. Add an `ActionSpec("my_id", "Label", "Tooltip")` to `MAIN_TOOLBAR`.
2. Map `"my_id"` to a method in `MainWindow._handlers()` and write that method.
   If it changes data, add the logic as a `Document` method (and test it in `tests/test_document.py`).

### Add an annotation type (e.g. arrow, text, redact)
Files: `imaging/annotations.py`, `gui/tools.py`, `tests/test_imaging.py`, `tests/test_gui_tools.py`
1. In `annotations.py`: a dataclass with a unique `kind`, decorated `@ANNOTATIONS.register`,
   with `draw(self, layer)`. Saving, loading and export pick it up automatically.
   Name size/position fields from `smooth.GEOMETRY_FIELDS` (or add the name there), so marks scale
   correctly when smoothed; `tests/test_smooth.py` fails on an unclassified numeric field.
2. In `tools.py`: add a tool to `default_tools()` (`RectTool` covers anything defined by a
   rectangle; write a new tool class for lines/points). The editor shows a button for it.

### Add an image operation (e.g. auto-resize, crop)
Files: `imaging/operations.py`, `tests/test_imaging.py`, plus a button (recipe above)
1. A dataclass with a unique `kind`, `@OPERATIONS.register`, and `apply(self, img) -> img`.
2. Button handler: `self.doc.set_operations(step_id, [...])`, then `self.editor.refresh()` and save.
   `Resize(max_width=…)` already exists; an "Auto-fit" button only needs step 2.

### Add or change a report template
- No code: put a JSON file in `Documents/SnapDoc/templates/`, e.g.
  `{"id": "acme", "name": "ACME (A4)", "page_size": "a4", "accent": "#C62828"}`.
  It appears in the Template dropdown on next start.
- Built-in: add a `replace(STANDARD, id=…, …)` line to `BUILTIN` in `export/templates.py`.
- New layout option: brand and layout numbers (logo, heights, gaps) go on `ReportTemplate`;
  per-report choices (cover page, contents, screenshots per page) go on `ReportSettings`
  (see [ADR 0001](adr/0001-report-layout-and-logo.md)). Use it in **both**
  `export/docx_export.py` and `export/pdf_export.py`, with a test in `tests/test_templates.py`.

### Add an export format (e.g. HTML)
Files: new `export/html_export.py`, `export/__init__.py`, new test file
1. Write `export_html(steps, settings, out_path, template=None)`; use `common.prepared_images`
   and `common.info_rows` so edits and the summary table match the other formats.
2. Register it in `EXPORTERS`; add an `ActionSpec` for an "Export HTML" button.

### Add a report setting (e.g. "Test case ID")
Files: `model.py`, `gui/settings_panel.py`, `export/common.py` (if shown in the summary table)
1. Add the field with a default to `ReportSettings` (old sessions load with the default).
2. One row in `SettingsPanel._build`, one line each in `_read` and `set_settings`.

### Add a per-step field (e.g. Pass/Fail status, notes)
Files: `model.py`, `session.py`, `gui/step_editor.py`, exporters
1. Add the field to `Step`; add it to `step_to_dict` / `step_from_dict` in `session.py`.
   If the session format changes meaning, bump `FORMAT_VERSION` and note it there.
2. Show/edit it in `StepEditor`; add a `Document` setter; print it in both exporters.

## Saved file format
`Documents/SnapDoc/sessions/<date_time>/`: lossless PNGs plus `session.json`
(format version 2; version 1 files still load). `session.json.bak` holds the previous save and is
used automatically if the main file is damaged.
