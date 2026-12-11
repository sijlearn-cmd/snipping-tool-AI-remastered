# SnapDoc developer guide (for beginners)

This guide assumes you have never programmed, or only a little. It explains the words, shows
how to set up, and how to make changes safely with Claude Code, one small task card at a time.
For deeper explanations see [LEARNING.md](../LEARNING.md); for how the code fits together and
step-by-step change recipes see [ARCHITECTURE.md](ARCHITECTURE.md).

## 1. The building blocks in plain words

- **Python** is the programming language SnapDoc is written in. A `.py` file is a text file of
  instructions. The code lives in `src/snapdoc/`, which makes it a **package** called `snapdoc`.
- **Libraries** are ready-made code other people wrote. SnapDoc uses **PySide6** (Qt: windows,
  buttons, lists), **Pillow** (images), **mss** (screenshots), **python-docx** (Word),
  **reportlab** (PDF) and **pynput** (hotkeys that work while SnapDoc is minimized). They are
  listed in `pyproject.toml` and installed with `pip`.
- **Virtual environment (`.venv`)** is a private folder holding those libraries just for SnapDoc.
- **Git** keeps the history of every change. A **commit** is a saved snapshot with a message; a
  **branch** is a separate line of work; **push** sends commits to GitHub; a **pull request (PR)**
  asks to merge a branch into `main`, where it can be reviewed and is checked by CI.
- **Tests** are small programs that check the real program still works. **pytest** runs every
  `tests/test_*.py` file: `.` = passed, `F` = failed. There are 120+ tests, including GUI tests
  that run without a screen ("offscreen").
- **ruff** checks style and common mistakes and formats code; **mypy** checks that types fit
  (e.g. you didn't pass text where a number is expected).
- **CI (continuous integration)** runs those checks on GitHub. A PR gets the quick ones (Linux, one
  Python version). Before anything merges, the whole batch gets everything: three Python versions,
  text recognition, and the Windows installer build.
- **Diff** means "what changed": removed lines shown with `-` (red), added lines with `+` (green).

## 2. One-time setup

1. Install **Python 3.11+** from https://www.python.org/downloads/ (Windows: tick **"Add python.exe to PATH"**).
2. Install **Git** from https://git-scm.com/downloads (accept the defaults).
3. Get the code: `git clone <repository URL>`, then `cd` into the folder.
4. Create the private environment and install SnapDoc in "editable" mode with the dev tools:

```bash
python -m venv .venv
```
   Activate it (Windows: `.venv\Scripts\activate`; macOS/Linux: `source .venv/bin/activate`), then:
```bash
pip install -e ".[dev]"
```

## 3. Running things (with the venv active)

| What | Command |
|---|---|
| Run the app | `snapdoc` (or `python -m snapdoc`, or double-click `run_windows.bat` / `run_mac.command`) |
| Run all tests | `pytest -q` (Linux/macOS without a screen: `QT_QPA_PLATFORM=offscreen pytest -q`) |
| Style, format and type checks | `ruff check . && ruff format --check . && mypy` |
| Rebuild the committed sample | `python samples/make_sample.py`, then open `samples/sample_report.pdf` |

A good test run ends like `120 passed in 9.8s`. Any `failed` means stop and look.

## 4. How the code is organised (the layers)

```
        ┌──────────────────────────────────────────────┐
 You →  │ src/snapdoc/gui/   windows, buttons, mouse   │  PySide6 / Qt
        │  main_window wires panels: step_list,        │  (the ONLY layer
        │  step_editor+preview+tools, report_header,   │   that imports Qt)
        │  capture_flow, session_controller, export_flow│
        └────────────────────┬─────────────────────────┘
                             │ signals → Document methods
        ┌────────────────────▼─────────────────────────┐
        │ core (src/snapdoc/, no Qt, fully tested)     │
        │  document.py  every edit to steps/settings   │
        │  model.py     Step, ReportSettings           │
        │  imaging/     marks + operations as data     │
        │  export/      Word, PDF, templates           │
        │  capture.py, geometry.py   screen grabbing   │
        └────────────────────┬─────────────────────────┘
                             │ session.py reads / writes
        ┌────────────────────▼─────────────────────────┐
        │ Documents/SnapDoc/sessions/<date_time>/      │
        │  step PNGs (never changed) + session.json    │
        └──────────────────────────────────────────────┘
```
Why: the logic can be tested without opening a window, and the look can change without
breaking exports. `tests/test_architecture.py` checks that only `gui/` imports Qt and that no
file grows past 1000 lines (Pylint's default).

## 5. Working with Claude Code, one card at a time

1. Open [`docs/tasks/README.md`](tasks/README.md). Pick the **first unticked card whose
   "Depends on" cards are done**.
2. Open the card. Read *Why* and *Acceptance criteria* so you know what "done" looks like.
3. Start a **new** Claude Code session on the repository (fresh = focused and cheaper). Paste
   the card's **Ready-to-paste prompt**.
4. Claude should read and change only the files on the card. If it wants to change many other
   files, ask why; usually the answer is a new card.
5. **Review the diff** in the pull request. Check that the changed files match the card, and
   that tests were added. Ask Claude: *"Explain this diff in plain words."*
6. **Check CI** on the PR: all checks green (tests, ruff, mypy). The Windows build runs on the
   merge train's batch and on main, not on every PR push.
7. **Try it yourself**: to get one PR's installer, open **Actions → build-windows → Run workflow**
   and pick the PR's branch, then download it from that run's artifacts (or run from the repo) and
   go through each acceptance criterion.
8. **Approve**: merge the PR, then tick the card in `docs/tasks/README.md`.
9. If something is wrong, describe exactly what you saw ("the arrow lands 20 px left of where I
   clicked when zoomed in"). That's the most useful feedback.

## Check the look before a UI PR

Tests can't tell you the window looks right. Render the real window to pictures and compare them with the mockup in `docs/design/`:

```
QT_QPA_PLATFORM=offscreen python scripts/render_ui.py out/            # 1280 x 800
QT_QPA_PLATFORM=offscreen python scripts/render_ui.py out/ --scale 2  # sharper, for people to look at
```

It writes `main-`, `settings-collapsed-` and `colour-popover-` PNGs for **light and dark** (generated sample steps, a temporary
folder and temporary settings; nothing of yours is touched). The Export menu can't be grabbed offscreen, so it isn't included.
**Every UI pull request attaches before/after pictures in both themes**, so the owner can compare them with `docs/design/`.

## Round 11 notes: the highlighter pen and the text-recognition unpack

**The `Marker` mark** (`src/snapdoc/imaging/annotations.py`, card 100, with notes in `changes/100-marker-stroke-mark.md`).
A highlighter stroke is data, like every mark: a list of `points` (screenshot pixels), a `width` (18 by default),
a `color` and an `opacity`. It has no Qt in it.
- **Multiply:** `apply(img)` draws the whole stroke as one mask, then multiplies the colour into the picture
  (`ImageChops.multiply`). White turns yellow, black stays black, and one mask means a self-crossing stroke
  is not darker where it overlaps. `draw()` does nothing; all the work is in `apply()`.
- **Simplify:** `imaging/stroke.py: simplify` thins a long path (Ramer-Douglas-Peucker) so saved sessions stay small.
- **The tool** (card 101): while you drag, the preview paints a temporary Qt stroke; on release the points
  become a `Marker` through `Document`. Shift at press = a straight line. Card 105: the width menu converts
  between line widths and the stroke's pen pixels with `colours.marker_width`.
- Old `highlight` boxes still load; they are not converted.

**Unpacking the text-recognition pack** (`src/snapdoc/ocr_models.py`, card 93, notes in `changes/93-ocr-pack-unpack.md`).
The download is 12 `.whl` files, and a wheel is a zip. After the checksum check they are unpacked into
`%LOCALAPPDATA%\SnapDoc\ocr\1\site\` (built in `site.part/`, then renamed, and unsafe paths refused), and a marker file
`.snapdoc-pack` is written last. "Installed" means that marker has the right version. Card 94 shows progress
and the real failure reason; card 104 sends a found-but-broken install to `ocr_setup.offer_repair`.
Card 95 makes the Windows build download the real pack and read text once (`--ocr`); unit tests use a fake engine.

## 6. Glossary
| Word | Meaning |
|---|---|
| Acceptance criteria | Checklist that says when a card is done |
| Annotation / mark | A shape on a screenshot (box, highlight, arrow…), stored as data, drawn at export |
| Branch | A separate line of changes in Git |
| CI | GitHub running the checks: quick ones on every PR, all of them (Windows build too) before a merge |
| Commit | A saved snapshot of changes with a message |
| Diff | The lines added and removed |
| Document | The object (`document.py`) through which every change to a session goes |
| Editable install | `pip install -e .`: Python uses your source files directly, so edits apply at once |
| Migration / format version | How an older `session.json` is upgraded when loaded (now version 2) |
| Operation | A whole-image edit stored as data, e.g. Resize (later Crop) |
| PR (pull request) | A request to merge a branch, where changes are reviewed |
| Qt / PySide6 | The toolkit that draws windows and buttons |
| Refactor | Reorganising code without changing what it does |
| Registry | A list that new mark or operation types add themselves to, so save/load/export pick them up |
| Session | One folder of screenshots plus `session.json` |
| Signal | Qt's way for a widget to say "this happened" so other code can react |
| Template | Report layout as data: page size, margins, colours (`export/templates.py`) |
| Test / pytest | Code that checks code; the program that runs those checks |
| venv | Private folder with this project's libraries |
