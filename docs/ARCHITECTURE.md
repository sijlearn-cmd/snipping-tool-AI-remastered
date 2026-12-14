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
    SD[step_details.py<br/>caption, result, report fields]
    RF[report_form.py<br/>header strip + Export dialog]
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
    CLK[ui_element.py + captioning.py<br/>clicked-control data, caption wording]
  end
  MW --> ACT & CAP & SL & ED & SD & RF & SC & EF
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
   (Pylint's default `too-many-lines`, an industry standard).

## Data flow of one capture

1. `CaptureFlow` hides the window, grabs the screen (`capture.py`), emits `captured(image, control)`,
   where `control` is an `ElementInfo` (`ui_element.py`) or None.
2. `MainWindow.add_image` → `Document.add_image` saves a lossless PNG and appends a `Step`.
3. `StepListPanel.set_steps` shows it; `SessionController.save` writes `session.json`.
4. On export, `export_flow.run_export` → `export.export(kind, …, template)` →
   `prepared_images` renders edited steps → the docx or pdf builder lays out pages from the template.

## Recipes

### Add a toolbar button
Files: `gui/main_window.py` (+ its test in `tests/test_gui.py`), `gui/actions.py` (only for a new spec field)
1. Add an `ActionSpec("my_id", "Label", "Name: what it does (Key)", icon="name")` to `MAIN_TOOLBAR`.
   Give it a `group` (a separator appears where the group changes; no `separator_before`).
   Other fields: `align_right` (this and later buttons sit at the right edge), `text_beside`
   (False = icon only), `split` + `menu` (button runs the action, arrow opens the menu), `accent`
   (the one primary button, property `accent="true"`), `menu` (ids of other specs, `"-"` = separator;
   put rare commands here, e.g. the ⋯ menu).
2. Map `"my_id"` to a method in `MainWindow._handlers()` and write that method.
   If it changes data, add the logic as a `Document` method (and test it in `tests/test_document.py`).
3. Add the icon to `gui/icons.py` (20 px grid, `STROKE = 5`, `PAD = 2`, helpers `g/line/poly/box/circle/dot`).

Step-list header buttons are different: `StepListPanel` only emits signals (`duplicateRequested`,
`replaceRequested`, `moveRequested(int)`, `autoFitRequested`) wired in `main_window._build_body`.
The accent Export button and the red Recording button are per-widget style sheets in `main_window.py`
(could move into `theme.py` later).

### Add a theme colour or text role
Files: `gui/theme.py`, its test
1. Add the token to both `LIGHT` and `DARK` (same keys), then use `$name` in the `QSS` template.
   Radii, spacing and type sizes are `RADIUS`, `SPACING`, `TYPE_SCALE`.
2. Widgets read live colours with `theme.current_tokens()` (inside `paintEvent`, so a theme switch shows
   on the next repaint) and pick text styles with `theme.set_role(label, "caption")`.
3. Never write a hex colour in `gui/` outside `theme.py`: `tests/test_architecture.py` fails on it
   (`COLOUR_ALLOW_LIST` covers only the crop dashes and `tools.Style` defaults).
   Check text pairs with `colours.contrast_ratio` (WCAG AA = 4.5 : 1).

### Add a mark-up tool key
Files: `gui/markup_bar.py`, `gui/tool_icons.py`, `gui/tools.py`, their tests
1. Make the tool in `gui/tools.py` (see "Add an annotation type" below).
2. Add `"my_tool": ("K", "icon_name")` to `markup_bar.TOOL_KEYS` (the one table the tooltip, shortcut and
   tests read) and its id to a group in `TOOL_GROUPS` (left-to-right order, divider between groups).
3. Draw the glyph in `gui/tool_icons.py` (`DRAWERS`); `icons.icon()` looks in `icons._DRAWERS` then there.
4. Colours and widths: `colours.palette_for(tool_id)`, `colours.uses_width(tool_id)`, `WIDTH_PRESETS` and
   `width_label` decide what the colour chip and width button show; `COLOUR_NAMES` names each colour.
   Keys are `QShortcut`s on the editor panel and ignored while a text field has focus.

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
Files: new `export/html_export.py`, `export/__init__.py`, `gui/export_flow.py`, `gui/main_window.py`, new test file
1. Write `export_html(steps, settings, out_path, template=None)`; use `common.prepared_images`
   and `common.info_rows` so edits and the summary table match the other formats.
2. Register it in `EXPORTERS` (`export/__init__.py`) and in `FORMATS` (`gui/export_flow.py`, the extension and
   the save-dialog filter). The Export dialog's format list reads `FORMATS`, so it shows up there too.
3. Add an `ActionSpec` for an "Export HTML" button in `MAIN_TOOLBAR` (the Export drop-down's menu).

### Add a report setting (e.g. "Test case ID")
Files: `model.py`, `gui/report_form.py`, `export/common.py` (if shown in the summary table), `tests/test_report_form.py`
The one form, `ReportForm`, is used twice: the header strip (`gui/report_header.py`) shows its `"header"`
rows, and the Export dialog (`gui/export_dialog.py`) shows its `"report"` rows.
1. Add the field with a default to `ReportSettings` in `model.py` (old sessions load with the default).
2. In `gui/report_form.py`: add the widget in `_make_fields()`, one row in `_build()` with
   `self._field(card, "Label", widget, section)` (section `"header"` for the strip, `"report"` for the Export
   dialog; the default is `"report"`), connect its signal in `_connect()`, and add one line each in `_read()`
   and `set_settings()`.
3. If the report shows the value, add it to `info_rows()` in `export/common.py`; Word, PDF, HTML and Markdown
   all read that table.
4. In `tests/test_report_form.py`, add a test that sets the field, checks that `_read()` writes it into
   `ReportSettings`, and that it comes back on `set_settings()`. Follow the tests already there.

### Add a hotkey action (e.g. a key for a new capture mode)
Files: `hotkeys.py`, `gui/capture_flow.py` (capture actions) or `gui/recorder_flow.py` (other actions),
`gui/shortcuts_dialog.py` (only for a non-capture action), `gui/main_window.py` (`KEY_TIPS`, only if the action
has a toolbar button), `hotkey_win.py` (only for a key Windows cannot hold), their tests
1. `hotkeys.py`: add `"my_action": "Label"` to `ACTIONS` (the label is the row name in the Shortcuts dialog).
   Then add its default key to **every** preset in `PRESETS` (`fkeys`, `printscreen`, `ctrl_shift_digits`).
   `test_presets_complete_and_unique` in `tests/test_hotkeys.py` fails if one is missing. `load()` falls back to
   `DEFAULT_PRESET` for a missing or unreadable saved key. Keys are Qt's portable text (`"Shift+F10"`), read
   by `parse()`.
2. Capture action (takes a screenshot): add `"my_action": "mode"` to `ACTION_MODES` and a label to
   `_ACTION_LABELS` in `gui/capture_flow.py`. `setup_hotkeys()` and `apply_hotkeys()` register every key in
   `ACTION_MODES`, so the key is bound with no more code. A new mode name needs a branch in
   `CaptureFlow._grab()`. `repeat_region` is the one action with its own branch in `_on_shortcut()`.
3. Non-capture action: `ACTION_MODES` only covers captures, so register the key in its own flow, as
   `gui/recorder_flow.py` does for `record` (`setup_hotkey`, `apply_hotkeys`, `key_text`). Then give
   `ShortcutsDialog._current()` and `_save()` the same special case that `"record"` has (`in_use` in
   `_save()`). Without it, the dialog saves the default key and never binds the new one.
4. Toolbar tooltip (optional): add `"button_id": ("my_action", "Label: what it does ({})")` to `KEY_TIPS` in
   `gui/main_window.py`. `_refresh_key_tips()` fills in the saved key at start-up and after Save.
5. Windows system keys: `hotkey_win.SystemHotkeys.register()` takes every binding and reports the ones that fail
   (`to_win()` turns the text into modifier flags and a virtual-key code; add a name to `_VK_NAMED` if one is
   missing). On macOS and Linux the same bindings go to pynput through `hotkeys.to_pynput()`.
6. Clash warnings: add a row to `_WINDOWS_MEANINGS` in `hotkeys.py` for a key that Windows or a common app uses.
   It shows as a note and never blocks Save. Two actions on one key do block Save (`hotkeys.duplicates()`).
7. Tests: `tests/test_hotkeys.py` (parse, presets, pynput text), `tests/test_hotkey_win.py` (`to_win`, and
   `register` with a fake `user32`), `tests/test_capture_flow.py` (the key is bound and used), and
   `tests/test_shortcuts_dialog.py` (row, clash, refused key, Save).

### Add a per-step field (e.g. Pass/Fail status, notes)
Files: `model.py`, `session.py`, `gui/step_editor.py`, exporters
1. Add the field to `Step`; add it to `step_to_dict` / `step_from_dict` in `session.py`.
   If the session format changes meaning, bump `FORMAT_VERSION` and note it there.
2. Show/edit it in `StepEditor`; add a `Document` setter; print it in both exporters.

### Add a sensitive-data detector (e.g. a licence plate)
Files: `src/snapdoc/sensitive.py` (one entry), `tests/test_sensitive.py` (one or more tests)
1. Add one `Detector(id, label, pattern, check)` to `DETECTORS`. `id` is a short, stable key (never
   reuse one); `label` is the name the tester reads; `pattern` is a compiled regex; `check` is an
   optional function that confirms a match, like `_luhn` for card numbers, so dates and order numbers
   are not flagged.
2. Nothing else changes. `find_sensitive()` uses every entry when no `kinds` are passed, and the
   "Find sensitive data" check on a step uses that call, so the new kind is picked up automatically.
3. In `tests/test_sensitive.py`, add a test with one value the detector must find and one lookalike it
   must not find, following the tests already there.

## Windows-only code
Four modules call Windows APIs (through `ctypes`, or `comtypes` for UI Automation). They do nothing on other
systems, and tests fake the Windows calls, so the suite runs on any OS.
- `src/snapdoc/hotkey_win.py` (system-wide capture keys through `RegisterHotKey`, see
  [ADR 0005](adr/0005-system-hotkeys.md)). `supported()` is true only when `sys.platform` is `win32`. Elsewhere
  `SystemHotkeys.register()` reports "not supported here" for every key, and `CaptureFlow` falls back to pynput
  (or to shortcuts that work only while SnapDoc has focus). Tests inject a fake `user32`.
- `src/snapdoc/gui/backdrop.py` (the Mica window background; Mica was left out of the first UI design, see
  [ADR 0003](adr/0003-ui-design-system.md)). `apply_mica()` changes the window only when the platform is `win32` and the Windows build is
  22621 or newer (Windows 11). In every other case it returns False and leaves the window untouched. It is called
  once from `gui/app.py`. Mica is applied through `DwmSetWindowAttribute`; the QSS only makes `QMainWindow` and
  `QToolBar` transparent so the Mica shows through.
- `src/snapdoc/window_info.py` (the front window's title and rectangle) also uses Windows ctypes and returns None
  elsewhere.
- `src/snapdoc/element_info.py` (the control under a click or with the keyboard focus, for smart captions) uses
  Windows UI Automation through `comtypes`, and `ctypes` for COM start-up. It asks with a time limit (0.3 s by
  default) and returns None on other systems. Its data class is in `ui_element.py`, which makes no Windows calls.

## Saved file format
`Documents/SnapDoc/sessions/<date_time>/`: lossless PNGs plus `session.json`
(format version 2; version 1 files still load). `session.json.bak` holds the previous save and is
used automatically if the main file is damaged.
