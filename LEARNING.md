# Learning notes

Beginner-friendly explanations of the ideas used in SnapDoc, with pointers to the real code.
New sessions add a short section here whenever they introduce a new concept.

---

## 1. Python packages and `pyproject.toml`
A **module** is one `.py` file. A **package** is a folder of modules with an `__init__.py`,
so you can write `from snapdoc.export import export_pdf`.

SnapDoc uses the **src layout**: the code lives in `src/snapdoc/`, not at the top of the repo.
That forces tests to use the *installed* package, which catches packaging mistakes early.

`pyproject.toml` is the package's ID card:
- `dependencies`: libraries SnapDoc needs (PySide6, Pillow, …). `pip` installs them for you.
- `[project.optional-dependencies] dev`: extras only developers need (pytest, ruff).
- `[project.scripts]`: creates terminal commands. `snapdoc = "snapdoc.gui.app:main"` means
  "typing `snapdoc` runs the `main()` function in `src/snapdoc/gui/app.py`".

`pip install -e ".[dev]"` installs the package in **editable** mode (`-e`): Python points at your
source folder, so code edits take effect without reinstalling.

## 2. Virtual environments
A **virtual environment** (`.venv/`) is a private copy of Python with its own installed libraries.
Each project gets its own, so upgrading a library for one project never breaks another.
`run_windows.bat` creates `.venv` on first launch and installs SnapDoc into it. `.venv` is in
`.gitignore`, so it is never committed; anyone can recreate it.

## 3. Qt basics (PySide6)
- **QApplication**: exactly one per program; it owns the screen connection and settings.
  See `src/snapdoc/gui/app.py`.
- **Widgets**: everything you see (window, buttons, list, text box) is a `QWidget`. They nest:
  `MainWindow` contains a splitter, which contains the step list, preview and settings form.
- **Signals and slots**: a widget *emits a signal* when something happens, and you *connect* it
  to a function (the *slot*). Example in `main_window.py`:
  `self.caption.textEdited.connect(self._on_caption_edited)` means "when the user types a caption,
  call `_on_caption_edited`". Our own classes define signals too, e.g.
  `RegionSelector.selected = Signal(object)` hands the cropped image back to the main window.
- **The event loop**: `app.exec()` starts a loop that waits for events (clicks, keys, timers,
  repaints) and calls the right code. Your functions must return quickly; a long task freezes the UI.
  Timers (`QTimer`) schedule work *later* without blocking. The capture delay and autosave both use one.
- **Painting**: custom widgets draw themselves in `paintEvent` with a `QPainter`
  (see `preview.py`, which paints the live watermark).

## 4. Why export is separate from the GUI
`src/snapdoc/export/` never imports Qt. Because of that:
- the same code builds reports from the GUI, from the command line (`snapdoc-report`), and in CI;
- tests can check a PDF without opening a window;
- a future web or Playwright integration can reuse it unchanged.
`tests/test_architecture.py` fails if someone accidentally imports Qt there. This is
**separation of concerns**: each layer does one kind of work.

## 5. pytest and fixtures
A test is a function named `test_…` that uses `assert`. Run them all with `pytest -q`.
A **fixture** prepares something a test needs; a test asks for it by naming it as a parameter.
In `tests/conftest.py`:
- `tmp_path` (built in) gives each test its own empty temporary folder;
- `make_png` creates fake screenshots there;
- `sample_steps` and `settings` build a typical report input.
`@pytest.mark.parametrize` runs one test with several inputs (see the DPI scales in
`tests/test_geometry.py`).

## 6. Mocking
**Mocking** = replacing a real dependency with a fake one during a test. CI machines have no
screen, so `tests/test_gui.py` uses pytest's `monkeypatch` to swap `capture.grab` for a function
that returns a generated image. File dialogs and message boxes are faked the same way, because a
real dialog would wait forever for a click that never comes. GUI tests run with
`QT_QPA_PLATFORM=offscreen`, which tells Qt to draw into memory instead of a monitor.

## 7. High-DPI screens (logical vs physical pixels)
At 150% Windows scaling, a 2560-pixel-wide screen is 1707 *logical* pixels wide to Qt and the mouse,
but the screenshot has 2560 *physical* pixels. To crop the right area SnapDoc multiplies by
`image width ÷ logical width`, measured per monitor (`geometry.logical_to_physical`). Putting this
math in a pure function (no Qt, no screen) let us unit-test 125/150/175/200% without those monitors.

## 8. Safe saving (atomic writes)
`session.save()` writes `session.json.tmp`, flushes it to disk, then *renames* it over the old file.
A rename is all-or-nothing, so a crash can't leave a half-written file. The previous version is
kept as `session.json.bak`, and `load()` falls back to it if the main file is damaged.

## 9. Continuous integration (CI)
`.github/workflows/tests.yml` tells GitHub to run, on every push and pull request: install, `ruff`
(a **linter**: it spots bugs and style problems without running the code), `pytest`, and then
build a sample report you can download from the run's *Artifacts* section. A red ❌ on a pull
request means something broke before it reaches `main`.

## 10. Packaging with PyInstaller
PyInstaller copies Python, the libraries and SnapDoc into one folder with `SnapDoc.exe`, so
colleagues can run it without installing Python. The recipe is `packaging/snapdoc.spec`.

## 11. Installers and smoke tests
A **customer** never sees the code. They get an **installer** (`SnapDoc-Setup.exe`), made in two steps:
1. **PyInstaller** bundles Python + libraries + SnapDoc into a folder with `SnapDoc.exe` (`packaging/snapdoc.spec`).
2. **Inno Setup** wraps that folder into one setup file that adds a Start-menu entry and an uninstaller
   (`packaging/installer.iss`).

Bundling can silently drop files a library needs at runtime. That really happened here: Word export
worked in the tests but crashed in the bundled app because python-docx's template files were missing.
A **smoke test** catches this kind of bug: a quick "does it basically work?" run of the *real* product.
`SnapDoc.exe --self-test` exports a sample report, and `build-windows.yml` runs it on the installed
copy, just as a customer would get it.

**Code signing**: Windows warns about installers from unknown publishers ("Windows protected your
PC"). Paid signing certificates remove that warning; until then, testers click *More info → Run anyway*.

## 12. Designing for change (the 0.3.0 restructure)
- **Model and view kept apart.** `document.py` holds the data and the rules (add, move, annotate).
  The panels in `gui/` only *show* data and *report* what the user did, through signals.
  `main_window.py` connects the two. This split is the idea behind MVC (Model–View–Controller),
  the most common structure for desktop apps.
- **Non-destructive editing.** Highlights, boxes and resizes are saved as small records
  (`{"kind": "highlight", "x": 10, ...}`) next to the untouched screenshot, and only drawn when a
  report is exported. Professional photo editors work the same way: everything stays undoable.
- **Plug-in registry.** `imaging/registry.py` keeps a dictionary from a name (`"box"`) to a class.
  A new annotation type registers itself with `@ANNOTATIONS.register`; saving, loading and export
  work without changes elsewhere. This is the *open/closed principle*: open to extension,
  closed to modification.
- **Configuration as data.** Report templates and toolbar buttons are lists of values, not code.
  A new template is a few lines of JSON; a new button is one `ActionSpec` line plus its handler.
- **Schema versioning.** `session.json` has a `version` number. New fields get defaults, so files
  saved by older versions still open, and unknown future annotation types are kept, not lost.

## 13. Professional project tooling
- **Formatter** (`ruff format`): one automatic code style, so diffs only show real changes.
- **Type checker** (`mypy`): reads the type hints (`def fit_image(px_size: tuple[int, int]) ...`)
  and reports mismatches before the code runs. It found 8 small issues on its first run.
- **pre-commit hooks**: run the formatter and linter automatically on every `git commit`.
- **CI matrix**: the same tests run on Python 3.11, 3.12 and 3.13 in parallel.
- **Dependabot**: opens pull requests when a library has an update, so security fixes aren't missed.
- **CHANGELOG + Semantic Versioning**: `MAJOR.MINOR.PATCH`. New features bump MINOR (0.2 → 0.3),
  bug fixes bump PATCH, incompatible changes bump MAJOR.
- **Size guard**: a test fails when a file passes 1000 lines, forcing a split before a file becomes
  a "hotspot" that every change (and every AI session) has to read.

## 14. Zoom and pan: two coordinate systems
- The screenshot has **image coordinates** (its own pixels); the widget has **view coordinates**
  (screen pixels). Zoom and offset convert between them: `view = offset + image × zoom`.
- Marks are always saved in image coordinates, so they stay in the right place at any zoom.
- **Zoom around the cursor:** remember which image point is under the mouse, change the zoom,
  then move the offset so that point is back under the mouse.
- The maths lives in `viewport.py` with no Qt, so it can be tested with plain numbers.

## 15. Calling the operating system directly (ctypes)
- **ctypes** lets Python call functions inside Windows' own DLLs, with no extra package.
  `window_info.py` asks Windows: which window is in front (`GetForegroundWindow`), where is it
  (`DwmGetWindowAttribute`), and what is its title (`GetWindowTextW`).
- Windows 10/11 windows have an invisible resize border; the "extended frame bounds" give the
  visible edge, so the screenshot has no strip of desktop around it.
- **Graceful fallback:** on other systems the function returns `None`, and the capture flow
  takes a full screenshot and says so in the status bar, instead of crashing.
- **Clamping:** a maximized window pokes a few pixels past the screen edge, so the rectangle is
  cut to the screens before grabbing (`capture.clamp_rect`).

## 16. Adding a field without changing the file format
- `Step.extra` is a free-form dictionary ("key → value") that was saved in `session.json` from
  the start. Step status, expected and actual live there, so old session files still open (a
  missing key simply means "not set") and no format version bump was needed.
- Planning ahead like this is called leaving an **extension point**.
- **Signals and slots (Qt):** the editor only *announces* "status changed to fail" (a signal);
  the main window *listens* (a slot) and asks `Document` to make the change. The widget never
  edits data itself, which keeps the rules in one testable place.

## 17. HTML and Markdown export: embedding and escaping
- **Data URI**: an image written *inside* the HTML as text (`src="data:image/png;base64,..."`).
  Base64 turns bytes into letters. The page gets ~33% bigger but needs no separate image files,
  so one .html file works offline and can be emailed.
- **Escaping**: user text is turned into harmless text before it goes into a page. `html.escape`
  turns `<script>` into `&lt;script&gt;`, so a browser *shows* it instead of *running* it. Skipping
  this is how "cross-site scripting" (XSS) attacks happen. In Markdown we also put `\` before
  symbols like `*` and `[` so a caption can't turn into bold text or a link.
- **Relative links**: Markdown can't hold images, so it points to `images/step_01.png` next to the
  .md file. Keep the folder with the file (commit or upload both) or the images break.
- Adding a format meant one new file plus one line in `EXPORTERS`: the registry design from section 12.

## 18. Drawing shapes with a little geometry (ellipse, line, arrow)
- A **line** is just two points; an **ellipse** is the oval that fits inside a rectangle.
- **Arrow head:** `atan2(dy, dx)` gives the line's direction as an angle. Step back from the tip
  along that angle to find the head's base, then go sideways (90° turned) to get its two corners.
- **Snap to 45°:** round the angle to the nearest multiple of 45° and keep the length; that's
  what holding Shift does.
- New shapes only needed a new dataclass + tool: the **registry** made saving, loading and export
  work with no other changes (the payoff of section 12).

### Click marker and desktop coordinates (card 20)
- **Desktop coordinates:** all monitors share one big coordinate grid. The main monitor starts at
  (0, 0); a monitor to its *left* has negative x (e.g. -1920). To find the pixel in that monitor's
  screenshot, subtract the monitor's top-left corner first, then scale for DPI.
- **Reuse over rewrite:** `screen_to_image` treats a click as a 1-pixel selection and calls the
  existing `logical_to_physical`, so the DPI maths lives in one place (DRY).

## 19. Pure functions: logic you can test without the app
- `captioning.suggest_caption(title)` takes text and returns text; it reads no screen, file or
  setting. That's a **pure function**: same input, same output, so a test is one line
  (`assert suggest_caption("Cart - Google Chrome") == "Cart"`).
- The messy parts (asking Windows for the title, reading the on/off setting) stay in the GUI
  layer, which just passes the result along. Keep the "thinking" pure and the "doing" thin.
- **Defensive input:** `None`, blank or 500-character titles all give a usable caption, so a
  missing title can never crash a capture.

## 20. Step results in reports: optional output and a space budget
- **"Absent means unchanged":** `status_summary()` returns `None` when no step has a status, and
  the exporters only add the *Result* row when there is one. Old reports come out exactly as
  before. Making new output *opt-in* like this is how features stay **backward compatible**.
- **One helper, every format:** the counting lives once in `export/common.py`, so Word, PDF and
  (for free) HTML and Markdown all show the same *Result* line.
- **A layout budget:** each page has a fixed height. Every extra line above a screenshot is
  subtracted from the space the image may use (`status_lines_height_in`), otherwise a tall
  screenshot spills onto an empty page.

## 21. Shared settings object (the mark Style)
- All drawing tools hold a reference to **one** `Style` object (colour, highlight colour, width).
  The colour bar changes that object; the next mark a tool makes reads it. No tool needs to be told.
- This works because Python passes objects **by reference**: five tools, one `Style` in memory.
- The "recent colours" list is plain Python (`colours.py`, no Qt) so it is easy to test; the GUI only
  saves `to_list()` in **QSettings** (Qt's small per-user settings store) and rebuilds with `from_list()`.

## 22. Themes: colour tokens and stylesheets
- A **colour token** is a named role (`window`, `text`, `accent`) instead of a raw colour like `#1e1f22`.
  A theme is just a dict of tokens, so dark mode is one more dict, not edits all over the code.
- **QSS** is Qt's version of CSS: `QPushButton { background: ... }` styles every button at once.
  `gui/theme.py` fills one QSS template from the chosen dict (`string.Template`, `$text` placeholders,
  because QSS itself uses `{ }`).
- **QSettings** remembers small choices between runs (the registry on Windows); the theme is read
  at start-up, before the window shows, so it never flashes the wrong colours.
- The **Fusion** style gives the same base look on Windows, macOS and Linux, so the stylesheet does too.

## 23. File size: the 1000-line limit
- **Industry standard:** Pylint (a common Python checker) warns when a file passes **1000 lines**
  (rule `too-many-lines`). There is no universal number; 1000 is simply the best-known default.
- **Best practice: split by job, not by squeezing.** A long file usually does several jobs.
  `main_window.py` did two (wiring the window *and* editing steps), so step editing moved to
  `gui/step_flow.py`. Packing lines tighter to pass a check (which we did once) fixes the number,
  not the problem. That trap has a name: **Goodhart's law** — "when a measure becomes a target,
  it stops being a good measure."

## 24. Non-destructive redaction (card 08)
- A redaction is stored as data (`Redact(x, y, w, h, mode)`) and applied only when rendering, so the
  original screenshot file never changes.
- **`apply` vs `draw`:** most annotations paint on a transparent layer. Redaction must change the
  screenshot's own pixels, so an annotation may have an optional `apply(img)` step that `draw_all` runs first.
- **Pixelate:** shrink the area to 1/12 size, then enlarge with NEAREST, which leaves big blocks.
  **Blur:** Gaussian blur. **Black:** solid fill.
- **Clamping:** rectangles are cut to the image bounds, so a redaction at the edge (or outside) can't crash.
  Unknown modes fall back to pixelate so data is never left visible by mistake.

## 25. Icons drawn in code (card 03)
- `gui/icons.py` paints each icon with `QPainter` (lines, boxes, polygons) onto a transparent picture:
  no image files, no new dependency.
- The icon colour is the theme's `text` token, so it is dark on the light theme and light on the dark
  theme; `retint()` redraws them after the theme button is pressed.
- **Data-driven toolbar:** a button's icon is just `ActionSpec.icon="name"`.

## 26. Environment details and privacy by design (card 18)
- `env_info.py` only gathers facts (no Qt), so it is tested without a window.
- Only `platform.system()`/`release()` are used, never `platform.node()` (the host name): a report
  that gets emailed shouldn't leak who or where it came from.
- **Graceful failure:** if the monitor query fails, that row is left out instead of crashing the export.
- **Backwards-compatible settings:** `ReportSettings.from_dict` ignores missing keys, so old sessions
  get the default `True`.

## 27. Merge conflicts and one-file-per-change (card 23)
Two branches that edit the same lines of one file conflict when merged. If each change writes its own new file, nothing overlaps, and a small script combines the files later. Many teams do this for release notes (for example the "towncrier" tool).

## 28. Remembering a setting (card 13)
QSettings stores small values on disk, so the app can reuse the last region after a restart. We save the rectangle as text ("x,y,w,h") and turn it back into numbers when needed, ignoring anything that looks wrong.

## 29. The clipboard (card 14)
The clipboard is a shared holding area the operating system gives every app. Qt reaches it through `QGuiApplication.clipboard()`: `setImage` puts a picture there and `setText` puts text. We first draw the step with its marks (`render_step`), so what you paste matches the report.

## 30. Order of operations (card 15)
Crop and Resize are both stored as data and applied to a copy of the image. Crop must run first (cut the part you want, then shrink it), so each operation has an `order` number and `apply_all` sorts by it, whatever order they were added in.

## 31. Painting with QPainter (card 04)
A widget with no picture to show can draw its own icon and text in paintEvent using shapes (rectangles, circles), so no image file is needed.

## 32. One-click tools and asking for input (card 07)
A `PointTool` turns a single click into a mark. When the mark needs typed text, the tool returns a small "request" (where was the click) instead of the mark, the editor shows a text box, and only when Enter is pressed does the request become a real mark. Esc throws it away, so nothing half-finished is saved.

## 33. Hiding the OS behind a small interface (card 21)
The mouse hook is real only on Windows, so `recorder.py` describes it as a tiny `ClickSource` (start, stop). The app uses pynput; tests use a fake that just calls the callback, so the click rules can be tested anywhere.

## 34. Hit testing (card 09)
To pick one shape out of many, the code asks each mark "is this click inside or near you?" and chooses the top-most one that says yes. Lines and outlines use a small tolerance so thin shapes are still easy to click. This logic has no Qt in it, so it is easy to test.

## 35. Signals as a one-way street (card 10)
The colour bar only announces a pick (`colourPicked`, `widthPicked`); the editor decides whether a mark is selected; `StepFlow` asks `Document.restyle_annotation` to change it. That method uses `dataclasses.replace` and only touches fields the mark has, so a Highlight (colour, no width) ignores a width change.

## 36. Undo with snapshots (card 11)
Before each edit, `Document.record_snapshot` saves a copy of the step's marks in `history.History`. Undo swaps the
current marks for the last copy and keeps the current ones for Redo; a new edit empties the Redo list.
Card 10's `restyle_annotation` must call `self.record_snapshot(step_id)` first. If it was not on main when this was written, add that one line there after merging.

## 37. Wiring vs logic: card 09 built the parts (hit-testing, `Document` methods, preview signals); card 24 only connects
them. The editor passes the preview's signals up, and `StepFlow` turns them into `Document` edits, then saves.

## 38. Saving on autosave (card 25)
The session controller already saves after every edit, so it also copies the few "keep for next time" fields into QSettings (`report_defaults/...`). A new session with nothing open reads them back.

## 39. Copy, don't share (card 26)
A duplicated step needs its own copies of lists and dictionaries (`copy.deepcopy`). If the copy pointed at the same marks list, editing the copy would silently change the original.

## 40. Non-destructive edits (card 27)
Auto-fit only adds a `Resize` operation to each step; the original PNG stays on disk. Exporters apply operations when they build a report, so you can change the width later or remove the operation and get the full-size image back.

## 41. Defaults keep old files working (card 28)
New settings get a default value, so a session saved before they existed still loads and looks exactly as it did. That is why the session format version did not change.

## 42. Header and footer variants (card 29)
A Word section can have a different first page: the cover gets an empty header and footer while later pages keep theirs. A huge logo is shrunk before it is embedded, so the file stays small.

## 43. Two-pass drawing for headers (card 30)
The PDF canvas draws headers and footers after the whole document is laid out, so it can print "Page X of Y". The logo uses the same pass. Page numbers count the cover as page 1, so step 1 shows "Page 2 of N". Missing or broken logo files are skipped, never an error.

## 44. Anchor links (card 31)
Giving an element an `id="step-3"` lets a link `<a href="#step-3">` jump straight to it, with no JavaScript.

## 45. Fitting two things on one page (card 32)
Each step gets half of the usable page height, minus room for its heading and the gap between them. Only the first heading on a page uses "page break before", so Word never starts a blank page.

## 46. Keeping content together (card 33)
reportlab's `KeepTogether` wraps a heading, notes and image so they move to the next page as one block and never split. Pairing steps works by sizing each image to half the page height before building, so nothing overflows.

## 47. Fields with a saved result (card 34)
A Word "field" such as a table of contents has two parts: the instruction (`TOC ...`) and the last result it computed. Apps that don't run fields show the saved result, so we write it ourselves. `w:updateFields` in settings.xml asks Word to recompute it on open.

## 48. Two-pass layouts (card 35)
A contents page needs page numbers that are only known after the pages are laid out. reportlab's `multiBuild` builds the document several times until the numbers stop changing, the same trick "Page X of Y" uses with a two-pass canvas.

## 49. Inline warnings instead of pop-ups (card 36)
When a user picks a bad file, a small red label under the button is calmer than a modal dialog, and it can't freeze automated tests. The choice is validated with the same `logo_file` helper the exporters use, so the form and the report agree.

## 50. Writing a file atomically (card 37)
The exporter writes to `report.json.tmp` and then renames it with `os.replace`, so a program reading the file never sees a half-written one, and a failed export leaves no partial file.

## 51. Data-driven toolbars (card 38)
Adding an export format took one line each in `FORMATS`, `MAIN_TOOLBAR`, the handler map and the icon table, with no new logic, because the toolbar and export dialog are driven by data tables.

## 52. Mutually exclusive options (card 39)
argparse's `add_mutually_exclusive_group()` makes two flags refuse to run together, and `choices=` lists the valid values in the error message. Reading the choices from the `EXPORTERS` registry means a new export format shows up in the CLI automatically.

## 53. Anti-aliasing by supersampling (card 40)
A computer screen is a grid of square pixels, so a slanted line drawn with "this pixel is on or off" looks like a staircase. Anti-aliasing fixes that by letting edge pixels be in-between shades. Supersampling is one simple way: draw the marks on a canvas 4 times bigger, then shrink it back, so each final pixel is the average of a 4x4 block. A block half covered by the line becomes half red. Horizontal and vertical edges that sit exactly on pixel borders stay sharp, because each block is fully in or fully out. Big images use a smaller factor so the enlarged canvas never gets too large for memory.

## 54. Design tokens and contrast (card 40)
A design token is a named value (a colour, a corner size, a text size) kept in one place, so widgets ask for "danger" or "radius_control" instead of writing a hex code. `colours.contrast_ratio` measures how readable one colour is on another (WCAG: at least 4.5 : 1 for text), and `theme.set_role(label, "caption")` picks a text style by name.

## 55. Drawing icons on a grid (card 41)
Icons are designed on a small 20 x 20 grid with a 2 px margin and scaled up (x 3.2) onto the 64 px canvas, so every glyph has the same size, stroke and breathing room. A tiny helper `g(x, y)` does the scaling, and tests check that no two icons look alike and none touches the edge.

## 56. Signals keep panels dumb (card 42)
`StepListPanel` only shows steps and emits signals such as `moveRequested(-1)`; it never edits the document. `main_window.py` connects each signal to a `step_flow` method, and `Document` does the real change. That is why the same action can come from a toolbar button, a header button or a right-click menu without copying logic.

## 57. Toolbar as data with groups (card 43)
An `ActionSpec` says which `group` a button is in; a separator appears where the group changes, `align_right` adds a stretchy spacer, and `menu` turns a button into a drop-down of other spec ids. Radio items (only one checked) come from a `QActionGroup`.

## 58. Split buttons and remembered choices (card 44)
A split button has a main part that runs the usual action and an arrow that opens a menu of alternatives. The app saves the last format in QSettings (`export/last_format`) only after a file was really written, so a cancelled dialog never changes your default. An unknown saved value falls back to Word.

## 59. Shortcuts that only work on focus (card 45)
A single-letter shortcut is risky: typing "arrow" in a caption must not switch tools. WCAG 2.1.4 allows single-key shortcuts that are active only on focus. The bar registers `QShortcut`s on the editor panel (so they work only while focus is inside it) and also checks that the focused widget is not a text field. Esc is left to the preview first, because it deselects a mark before it puts the tool down.

## 60. Plain data outside the GUI (card 46)
Names, palettes and width presets are constants and tiny functions in a module that never imports Qt, so they can be tested without a window; the GUI just reads them.

## 61. Popups and custom painting (card 47)
A Qt popup (`Qt.Popup`) closes itself on an outside click or Esc, so a small pick-a-colour panel needs no extra code. When QSS cannot draw a shape (a ring with a gap around a round swatch), a widget can paint itself in `paintEvent` using the theme's colour tokens.

## 62. Reading colours at paint time (card 48)
A widget's paintEvent runs again after every update(), so reading theme.current_tokens() inside it (not in __init__) means a theme switch shows up on the next repaint with no extra wiring.

## 63. Guarding a design rule with a test (card 49)
A test can read source code as a tree (`ast`) and check string literals while ignoring docstrings and comments. It keeps the "colours live only in theme.py" rule from drifting back.

### Notes for card 50 (docs)
- CLAUDE.md "Gotchas": `tests/test_architecture.py` fails on any `#abc` / `#aabbcc` string literal in `gui/` outside `theme.py`, apart from `COLOUR_ALLOW_LIST` (`step_editor.py` crop dashes, `tools.py` Style defaults); use `theme.set_role` or a theme token.
- Extra file changed beyond the card's first list: `gui/colour_popover.py` (fallback `"#000000"` became `PALETTE[0]`).

## 64. Docs in one card (card 50)
Feature cards leave a "docs lines" note instead of editing shared docs, so parallel PRs never conflict. One later card folds those notes into the guides in a single pass.

## 65. Why a button can be 0 px wide (card 51)
A style sheet's padding is taken from a widget's size. The theme gave the group box 12 px of padding on each side, which left no room in a 40 px strip, so Qt squeezed the button to 0 px. Fix: drop the padding while folded and give the button a fixed size.

## 66. Translucent windows (card 52)
A window with `WA_TranslucentBackground` only shows what you paint yourself, so a style-sheet background was never drawn and the screenshot showed through. We dropped translucency and round the corners with `setMask`, so every visible pixel is the opaque `panel` colour. The corners are 8 px round (`RADIUS["overlay"]`), but the mask edge is not anti-aliased, a small trade for guaranteed opacity.

## 67. Save and restore window state (card 53)
Hiding a window and calling `showNormal()` resets a maximized or snapped window. Saving `saveGeometry()` and `windowState()` before hiding, then restoring both and calling `show()`, puts it back exactly, and Qt also pulls it back on-screen if a monitor was unplugged.

## 68. Style sheets and QProxyStyle (card 54)
A Qt style sheet (QSS) can set colours, borders and sizes, but it cannot draw a shape such as a tick or a chevron without an image file. SnapDoc keeps no image files, so a small `QProxyStyle` (`SnapStyle` in `theme.py`) wraps Fusion and paints those two shapes with QPainter in the current theme colours. A splitter handle is made a thin line by giving it a 1 px content width and window-coloured borders on each side, which keeps a 5 px drag area.

## 69. Painting your own list rows (card 55)
A QStyledItemDelegate lets you draw each row yourself. SnapDoc lets Qt draw the thumbnail and selection, then draws the caption itself with QTextLayout, which wraps it to two lines and elides the end with "…". Icons made once at start-up keep their old colour, so a `retint()` method redraws them when the theme changes.

## 70. Scroll areas and size hints (card 56)
A `QScrollArea` shows a taller widget through a small window and adds a scroll bar. Qt layouts also ask each widget for its minimum size; a long check box text can force a pane wider than the splitter allows, so such widgets use the `Ignored` size policy and the scroll area gets its own minimum width.

## 71. Rendering the window offscreen (card 57)
Qt can draw a window into an image without showing it on screen (`QWidget.grab()`), so a script can take "screenshots" of the app on a server and a person can check the look before merging.

## 72. Palette PNGs (card 58)
A PNG with at most 256 colours ("P" mode) is much smaller than a full-colour one, and screenshots have few distinct colours, so quantizing barely changes how they look. Dithering is off because its noise makes PNGs bigger.

## 73. Draw first, shrink after (card 59)
Marks and redaction are painted at full size, and only then is the picture shrunk. Shrinking first would blur the marks and could smear a redaction. A "budget test" fails when a file grows past an agreed size, so the saving can't quietly disappear.

## 74. One source of truth for a setting (card 60)
The settings panel's drop-down and the Export menu's Quality sub-menu both edit `ReportSettings.image_quality`, and the menu always goes through the panel. The menu fills its size estimates only when it opens (`aboutToShow`), so the toolbar stays fast.

## 75. Non-blocking notices (card 61)
A modal dialog stops everything until it is closed. A small widget in the status bar tells the user the same thing without blocking, and it can hold a button for the fix. It is also easy to test: find the widget and click its button.

## 76. Copying a PNG into a PDF without unpacking it (card 62)
ReportLab normally decodes each PNG into raw pixels and compresses them again, which throws away PNG's row filters and 256-colour palette. A PDF can hold PNG data as is (Flate with a "predictor"), so we copy the compressed bytes and only describe them to the PDF. Result: same size as the PNG, no new library.

## 77. Optional downloads with pinned hashes (card 63)
A big, optional part of an app can be downloaded only when a user first needs it, so the installer stays small. Pinning each file's exact name and SHA-256 hash means the app can prove it got the same bytes the team reviewed, which blocks a tampered or swapped download.

## 78. Check digits (card 64)
Card numbers use the Luhn check and IBANs use mod 97, so a pattern match is confirmed by a small sum. This keeps order numbers and dates from being flagged as secrets.

## 79. Keep sensitive data out of the saved file (card 65)
The found text lives only in a `Review` object in memory. Accepting turns each proposal into a plain black rectangle mark, so `session.json` holds coordinates, never the text. Black is used because pixelate and blur keep some of the original pixels.

## 80. Lazy imports (card 66)
A heavy library is imported inside the function that needs it, not at the top of the file. SnapDoc then starts fast and keeps working when the library is not installed.

## 81. Checking a download before trusting it (card 67)
A file is saved under a temporary name first, and its SHA-256 fingerprint is compared with the one we pinned. Only a match is renamed into place, so a damaged or swapped file never gets used.

## 82. Work off the UI thread (card 68)
Text recognition can take seconds. A `QRunnable` on `QThreadPool` does the slow work and sends its result back through a Qt signal, which Qt delivers on the UI thread. The worker never touches a widget, so the window keeps responding. A token number lets the flow ignore an answer that arrives after the tester moved to another step.

## 83. Work off the UI thread (card 69)
A download can take minutes, so it runs in a QRunnable on the thread pool and reports progress through Qt signals; the window never freezes and the worker never touches a widget.

## 84. Doing slow work off the UI thread (card 70)
Reading text from an image can take seconds. If it ran on the UI thread the window would freeze, so a QRunnable does the work in a thread pool and reports back with a signal. The status bar shows "Reading text…" meanwhile.

## 85. Do slow work one piece at a time off the UI thread (card 71)
The all-steps search reads one step, waits for the answer signal, then starts the next. The window stays responsive, progress is easy to show, and Cancel just ignores any answer that arrives late.

## 86. Write docs for what the code does today (card 72)
A user guide should promise only what works. Features still being built are marked "(coming soon)", so a tester is never told to click something that does nothing. Checking each claim against the code, not memory, keeps the guide honest.

## 87. Wiring is its own job (card 73)
A feature can be built but unplugged: `RedactionFlow` needed its steps and a listener from outside. A small `redaction_wiring.py` plugs them in, so the already-long `step_flow.py` does not grow.

## 88. Keys as data (card 74)
Instead of writing "F10" inside the code that listens for it, we keep a table of action to key text. Presets, clash checks and saving all work on that table, so changing a key never means editing the capture code.

## 89. Listening vs owning a key (card 75)
A keyboard *listener* (pynput) hears every key but can't stop it reaching other apps. A *system hotkey* (Windows `RegisterHotKey`) asks the OS to own one key combo: only SnapDoc gets it, and the OS says "already taken" (error 1409) if another app owns it first.

## 90. Reusable widgets by composition (card 79)
A widget that does one job (the report form) can be built once and placed inside other widgets, like the settings panel or a dialog. The panel keeps its old names by passing them on to the form, so nothing that used the panel has to change. A `sections` argument lets each place show only the rows it needs.

## 91. A window with no parent (card 88)
A Qt window that has a parent hides when the parent hides. The mini bar has no parent, so it stays on screen while the main window is hidden. Its saved position is checked against the connected screens, so an unplugged monitor can't strand it off-screen.

## 92. Letting the operating system hold a key (card 76)
`RegisterHotKey` tells Windows "this key combination is mine". Windows then sends only SnapDoc the key press, so the app being tested never sees it, and if another app already owns the key, Windows says so (error 1409). The calls live on one small thread with its own message loop, and tests swap in a fake `user32` object so this runs on any system.

## 93. Draw from data (card 80)
`page_sketch.sketch()` returns plain boxes in page fractions (0-1) with no Qt, so it is easy to test; the dialog only paints them. Keeping layout maths separate from painting is why the tests need no screen.

## 94. Growing a text box (card 83)
A QPlainTextEdit can wrap long text; the box counts its wrapped lines and sets its own height (1 to 3 lines), so long captions stay visible without a scroll bar.

## 95. Windows that don't steal focus (card 86)
A Qt tool window with `WA_ShowWithoutActivating` and the always-on-top flag can pop up over another program without changing which window is active. A single-shot QTimer closes it, and tests call the timer's `timeout` signal directly instead of waiting 6 seconds.

## 96. One place for a setting (card 77)
The capture and record code used to hard-code its keys. Now both read the saved choice, so changing a key in one place changes it everywhere. If Windows refuses a new key, the old key keeps working, because the code puts the refused action back on its old key.

## 97. Passing a callback (card 81)
`run_export` doesn't know about the main window, so the window hands it a function (`on_settings_changed`). The export code calls it when the dialog changed the settings, and the window refreshes its own panel. This keeps the export code free of window details.

## 98. Paint at draw time, not at build time (card 84)
The edge is drawn in the row's `paint` method and reads the theme colour then, so a theme switch shows on the next repaint with no rebuild. The colour is never the only signal: the dot and the "Result: Fail" text carry the meaning too.

## 99. Giving focus back (card 87)
Windows gives every window a number called a handle. The card notes the front window's handle before it appears, and asks Windows to bring that handle forward when you finish. The Windows calls are passed in as an object, so tests can use a fake one on Linux.

## 100. Warning vs error (card 78)
A warning tells the tester a key has another meaning (Shift+F10 opens a context menu) but lets them go on; an error (two actions on one key) stops Save. Keeping the two apart stops a form from nagging about things that still work.

## 101. Event filters (card 85)
An event filter is a small object that watches another widget's events, here its resize, without changing the widget's class. The toolbar uses one to measure how wide its buttons need to be and switch between icon-and-label and icon-only.

## 102. Asking the OS for a look (card 89)
Windows' compositor (DWM) can draw a window's background. We ask it through one API call; if it refuses, we change nothing, so the app never ends up half-styled.

## 103. Remembering "seen it" (card 90)
A first-run hint is just a yes/no flag in QSettings (`ui/first_run_done`). The widget reads it when it is built and writes it when the button is clicked, so a restart keeps the choice.

## 104. One widget, several homes (card 82)
`ReportForm` holds the fields and the read/write logic once. The header strip moves three of its fields into one row, and the Export dialog shows the rest, so no settings logic is copied.

## 105. Docs follow the code (card 91)
A guide is only useful if every file name and key in it exists today. This card checked each recipe's file names and each shortcut against the code on main, and removed "coming soon" notes that the code had already made true.

## 106. Multiply blending (card 100)
A real highlighter tints the page instead of covering it. "Multiply" does that: each pixel is multiplied by the colour, so white becomes yellow but black stays black. The stroke is drawn once as a single mask, so overlapping parts are not counted twice. Long strokes are thinned with the Ramer-Douglas-Peucker algorithm, which drops points that lie on a nearly straight line.

## 107. Drawing live, then saving (card 101)
While you drag, the preview paints a temporary stroke with Qt (a round pen, multiplied into the picture). On release the tool turns the same points into a saved `Marker` mark, so what you see while drawing matches the export.

## 108. A command is not a tool (card 102)
A tool (Box, Redact) stays "on" and changes what your mouse drag does. A command (Find sensitive data) runs once and is done, so its button is not checkable and never changes the active tool. Single-letter shortcuts are for quick, harmless tools and stop working while you type; a slow job gets a modifier shortcut (Ctrl+Shift+D) so a stray letter can't start it.

## 109. Write docs from the merged result (card 103)
Docs for a round are written after its cards merge, so they describe what the app does now (including late fixes such as cards 104 and 105), not what was first planned. The guides use the neutral theme name "Navy and sky".

## 110. Found is not the same as working (card 104)
`ocr.available()` only checks that a module can be found; it never loads it, so it stays cheap. A half-broken install passes that check and fails later, when the engine really starts. The fix is to handle the failure where it happens (the worker reports "unavailable") and send it to one shared helper, `ocr_setup.offer_repair`, so the three callers do not each invent their own error handling.

## 111. Two units for one setting (card 105)
The width menu speaks in line widths (2/4/6/10) but a highlighter stroke stores pen pixels (line width x 4.5). Convert in one place going in (`marker_width`) and the reverse going out, so the menu and the mark never disagree.

## 112. Remembering a window size (card 92)
QSettings can store a window's width and height, but a saved size may not fit a new monitor, so clamp it to the screen's available area before using it.

## 113. A wheel is a zip file (card 93)
A Python `.whl` is a zip with a different name. Downloading it is not enough: it must be unpacked into a folder Python can import from. When unpacking any zip, refuse paths that start with `/` or contain `..`, or a bad file could write outside the folder (zip-slip). Unpacking into a `.part` folder and renaming it at the end means a half-finished job is never used.

## 114. Check the result, not just the step (card 94)
A download that "succeeded" is not the same as a feature that works. The dialog now starts the engine once on the worker thread and reports the real reason if it fails, so the tester isn't left guessing.

## 115. End-to-end check on the real platform (card 95)
Every unit test uses a fake text-recognition engine, so none of them could notice a broken download. One slow test on the real target (Windows, the built exe) catches what fakes cannot. It is opt-in (`--ocr`) and the pack is cached, so it costs little.

## 116. Themes as data (card 96)
A theme is just a dictionary of colour tokens with the same keys as the others, so adding one needs no new widget code. A test checks the contrast of each text colour against its background (WCAG 2.x), which is why the brighter logo blue was replaced by a slightly darker one.

## 117. Templates are data (card 97)
A new report look is one new entry in `export/templates.py`; the exporters already read every colour from the template, so no exporter code changed. Older builds that don't know the template id fall back to Standard.

## 118. Capping a value with clamp (card 98)
`fit_zoom` used a clamp (keep a number between a lowest and highest value). Changing the highest value from 8.0 to 1.0 was the whole fix: "never bigger than real size".

## 119. Sizing inputs to their content (card 99)
A box stretched across a wide screen is hard to scan. Give each field a minimum and maximum width and add a stretch at the end of the row so spare room goes to empty space instead of the fields.

## 120. Two-tier CI (owner request, 2026-12-11)
Quick checks on every PR give fast feedback; the slow, expensive ones (Windows, every Python version) run once on the combined batch just before merging. That's how merge queues and big teams keep main strict without paying for the full suite on every push.

## 121. A split button with a remembered choice (card 106)
A split button runs one action when you click its face and shows a menu on the arrow. Saving the last pick in QSettings makes the face repeat it, so the common case stays one click.

## 122. Putting details beside the thing they describe (card 108)
An inspector panel (as in Snagit or Figma) keeps a step's fields next to its screenshot instead of above and below it, so the picture can be taller. In code, `StepDetails` is its own widget and the main window places it in a three-way splitter; `QSettings` remembers the width, and a saved width that no longer fits the window is ignored in favour of the default.

## 123. Wording as data (card 109)
`CLICK_WORDING` is a table from kind of control to a sentence template, so changing a caption means editing a table row, not code. Names are checked with the same detectors as the sensitive-data search, so an email address never ends up in a caption.

## 124. Asking Windows what is on screen (card 110)
UI Automation is the interface screen readers use to ask an app "what control is here?". SnapDoc asks on a short-lived thread with a 0.3 s limit, so a slow app can never freeze it, and tests use a fake answer so they run on any computer.

## 125. Frozen apps and generated code (card 111)
Some libraries write code the first time they run (comtypes writes its Windows UI Automation wrapper). A packaged app may not be able to, so the build makes it first and bundles it, and the self-test proves it loads.

## 126. Session-only data (card 112)
Exporters read only the step fields they name, so a new key in `Step.extra` stays out of reports. A test over all five formats proves it.

## 127. Slow work beside the click, with a deadline (card 113)
The control lookup starts at once on a worker thread, in parallel with the 0.3 s settle wait, and the step is added when both are ready or after 0.9 s, whichever comes first. A token per click means a late answer for a step already added is simply dropped.
Check boxes change state about 0.5 s after the click, so for check boxes the worker asks a second time at 0.5 s (total under 0.9 s).
`recorder.caption_source` reuses `captioning._usable` so the stored source follows the same privacy rule as the caption (a name that looks like personal data is never stored).

## 128. Read the world before you change it (card 114)
`CaptureFlow` reads the focused control the moment SnapDoc has hidden itself and before the overlay opens. After that, focus belongs to SnapDoc. The `captured` signal now carries the control (`ElementInfo | None`) instead of a string, so the receiver decides the caption and the saved caption source.

## 129. A setting needs a switch (card 115)
A QSettings value like `auto_caption` can work for months with no way to change it in the app. A checkable menu item bound to the same key gives the tester control, and it is remembered after a restart.

## 130. Check the docs against the running app (card 116)
A guide that names a button which no longer exists sends testers looking for something that is not there, so every sentence should be checked against the code or the screen before it is written. The renders in `docs/design/round12-evidence/` are made from the real window, which makes them the best check: they showed two layout problems (cut-off labels and an overlap) that no unit test would catch.

## 131. Announcing that something is about to happen (card 117)
A Qt signal can say "this is about to start", not only "this finished". `CaptureFlow.starting` fires once a capture is accepted, and the quick card closes itself on hearing it, so the capture code does not need to know the card exists. Firing it after the refusal checks matters: a capture that never happens should not remove anything.

## 132. Escaping depends on where text lands (card 119)
The same note needs different protection in each format. HTML needs `<` and `&` written as entities and `<br>` for a new line. Markdown also reads the start of a line: `- ` makes a list and `1.` a numbered one, so those get a backslash, and lines need a blank line between them or they merge into one paragraph.

## 133. Give a computed size a floor (card 121)
The picture's height was "space left after the notes". With enough notes that number went below zero.
When you subtract to get a size, decide what happens when little or nothing is left: here the picture
keeps its full size and flows to the next page.

## 134. Typed by a person or set by the program (card 118)
Qt's `textEdited` signal fires only when a person changes a text box; `setText` in code does not trigger it. The card uses it to know whether it has anything new to save. A small window can also watch another window's events (an "event filter"), here to save its text when the main window closes.

## 135. Don't share output folders (card 120)
Two reports writing to one `images/` folder silently overwrote each other. Name a folder after the file it
belongs to, delete only files your program certainly made, and percent-encode names in links (a space
becomes `%20`) so they still work.

## 136. Keeping data you can't show (card 122)
The app saves by writing the whole list of steps again, so anything left out of the list when
loading is deleted at the next save. Now a step whose picture is missing is set aside exactly as it
was read, remembers which steps came before it, and is slotted back in when the file is written.
The general rule: when a program can't use some data, it should pass it through, not drop it.

## 137. Cleaning up after any error (card 124)
The app hides its window before a screenshot, so every way out of that step has to show it again. The old code only expected our own `CaptureError`; any other error skipped the "show the window" line and left the app invisible and "busy". At a point like this it is right to catch every `Exception`: log the full details for the developer (`log.error(..., exc_info=error)`), show the tester one plain sentence, and undo what was half done (the window, the busy flag, any overlay already on screen). Keep the `try` block small: handing the finished image to the rest of the app happens after it, so a bug there is not reported as a failed capture.

## 138. Fonts, glyphs and shaping (card 131)
A font only has pictures (glyphs) for some letters; a missing one prints as a box. Nepali also needs *shaping*: letters join and swap places, so a program (HarfBuzz) must pick the right glyphs first. Text copied out of a PDF can look right while the page is wrong, so check the rendered page as an image.

## 139. Naming data by its content (card 132)
The PDF stores each picture once by naming it with a hash (a short fingerprint) of its content. The fingerprint
must cover everything that changes how the picture looks: with a colour palette, the pixels are only colour
numbers, so leaving the palette out gave two different pictures the same name.

## 140. Data tied to the old picture (card 123)
A crop is saved as "keep this rectangle", measured in the pixels of one particular screenshot. The picture
file is never cut, so the rectangle stays in the step's data. Swap in a picture of another size and the
same numbers can point at a tiny corner, or outside it. When you replace something, check what else was
measured against it: marks and crop are (so they are removed), but "shrink to at most 1000 px wide" is
not (so it stays). A test that reproduces the bug is written first and seen to fail, which shows it really
checks the fix.

## 141. Making drawn buttons fit their row (card 126)
The result buttons are painted by hand, so no Qt layout resizes them for us. One function, `row_button_rects`, works out
where they sit, and both painting and clicking use it. When the row is too narrow, it shrinks all three in proportion,
never below 24 px. Pictures: `changes/126-pictures/`.

## 142. Text in a PDF does not wrap by itself (card 127)
In the page header and footer, a PDF draws text exactly where it is told, even past the edge of the paper. The program has to measure the text's width first and shorten it if it is too wide.

## 143. Redact the value, keep the label (card 130)
A search pattern can name one part of its match (here `value`), so `Password: x` blacks out only `x` and the report still says what was hidden. Where two patterns overlap, the earlier one in the list wins, so whole secrets are listed first. A search like this is a helper, not a guarantee: the tester still reviews the screenshot.

## 144. Files can disappear while a program runs (card 125)
A step only remembers where its picture is saved, not the picture itself. Someone can delete that file while the app is open, so the app checks that it is there (or catches the "file not found" error) and shows a message instead of failing.

## 145. Undo with a stack (card 128)
Each delete is remembered in memory as a list of (position, step) and pushed on a stack (last in, first out).
Undo takes the newest one off and inserts the steps at their old positions. Nothing is written to disk, so
opening or starting a session begins with an empty stack.

## 146. One-line and multi-line text boxes (card 129)
In Qt, `QLineEdit` holds one line and `QPlainTextEdit` holds many. The new `NoteEdit` class builds on the
caption box (inheritance) and overrides only what differs: its height, and that Enter and paste keep line
breaks. `setTabChangesFocus(True)` makes Tab move to the next field instead of typing a tab.

## 147. Fonts, glyphs and shaping (card 133)
A *glyph* is one drawn shape in a font. In English one letter is one glyph, but in Nepali letters join and swap places,
so "क् + ष" becomes one new shape. Working out the shapes is called *shaping*; the HarfBuzz library (`uharfbuzz`) does it,
as it does in Chrome. No single font has every letter, so SnapDoc cuts text into *runs* and picks a font for each:
Noto Sans for "Step 1", Noto Sans Devanagari for "नेपाली", Noto Sans SC for "中文". The test reads the drawn shapes back
from the PDF, because text copied out of a shaped word is not reliable.

## Principles followed
- **Single responsibility**: each module has one job (`capture.py` grabs pixels, `session.py`
  saves, `export/` writes documents, `gui/` shows things). Small files are also cheaper for an AI
  assistant to work on: it reads one file instead of the whole project.
- **DRY (Don't Repeat Yourself)**: shared bits live once, e.g. `export/common.py:info_rows` is used
  by both Word and PDF export.
- **Testable design**: logic that doesn't need a screen (geometry, session, export) is kept out of
  the GUI, so it is tested fast and reliably. Constructor arguments like
  `MainWindow(base_dir=..., global_hotkeys=False)` let tests use temp folders.
- **Clear naming**: `logical_to_physical`, `check_supported`, `schedule_save` say what they do.
