# SnapDoc developer guide (for beginners)

This guide assumes you have never programmed, or only a little. It explains the
words, shows you how to set things up, and how to make changes safely with Claude Code.

## 1. The building blocks in plain words

- **Python** is the programming language SnapDoc is written in. A `.py` file is a
  text file with Python instructions. You run it with `python app.py`.
- **Packages** are ready-made code other people wrote. SnapDoc uses:
  **PySide6** (windows, buttons, lists: the "Qt" toolkit), **Pillow** (images),
  **mss** (screenshots), **python-docx** (Word files), **reportlab** (PDF files),
  **pynput** (keyboard shortcuts that work even when SnapDoc is minimized).
  They are listed in `requirements.txt` and installed with `pip`.
- **Virtual environment (`.venv`)** is a private folder holding those packages just
  for SnapDoc, so they don't clash with other programs.
- **Git** keeps the history of every change. A **commit** is a saved snapshot with a
  message. A **branch** is a separate line of work, so experiments don't touch the
  main version. **Push** sends your commits to GitHub; a **pull request (PR)** asks
  to merge a branch into the main one.
- **Tests** are small programs that check the real program still does what it should.
  We use **pytest**: it finds files named `test_*.py` in `tests/`, runs them, and
  prints a dot for each pass and an `F` for each failure.
- **Diff** means "what changed": removed lines shown with `-` (red), added lines with `+` (green).

## 2. One-time setup

1. Install **Python 3.10 or newer** from https://www.python.org/downloads/
   (Windows: tick **"Add python.exe to PATH"**).
2. Install **Git** from https://git-scm.com/downloads (accept the defaults).
3. Get the code: `git clone <repository URL>`, then `cd` into the folder.
4. Start the app once with `run_windows.bat` (Windows) or `run_mac.command`
   (macOS/Linux). The first run creates `.venv` and installs everything.
5. Install the test tools (after card 01 is done):
   - Windows: `.venv\Scripts\python -m pip install -r requirements-dev.txt`
   - macOS/Linux: `.venv/bin/python -m pip install -r requirements-dev.txt`

## 3. Running things

| What | Windows | macOS / Linux |
|---|---|---|
| Run the app | double-click `run_windows.bat` | double-click `run_mac.command` |
| Run all tests | `.venv\Scripts\python -m pytest -q` | `.venv/bin/python -m pytest -q` |
| Make the sample report | `.venv\Scripts\python samples\make_sample.py` | `.venv/bin/python samples/make_sample.py` |

A good test run ends with something like `23 passed in 1.2s`. Any `failed` means stop and look.

## 4. How the code is organised (the layers)

```
        ┌─────────────────────────────────────────┐
 You →  │  gui/   windows, buttons, mouse & keys  │  (PySide6 / Qt)
        │         thin: only passes things on     │
        └───────────────────┬─────────────────────┘
                            │ calls
        ┌───────────────────▼─────────────────────┐
        │  core/  the actual logic, no windows    │  (plain Python + Pillow)
        │  session · annotations · render ·       │
        │  export (Word/PDF) · capture            │  ← tested by tests/
        └───────────────────┬─────────────────────┘
                            │ reads / writes
        ┌───────────────────▼─────────────────────┐
        │  Documents/SnapDoc/sessions/…           │
        │  step PNGs (never changed) + session.json│
        └─────────────────────────────────────────┘
```
Why: logic in `core/` can be tested without opening a window, and the GUI can be
redesigned without breaking exports. Today the code is still in 4 flat files;
cards 02–04 move it into this shape.

## 5. Working with Claude Code, one card at a time

1. Open [`docs/ROADMAP.md`](ROADMAP.md). Pick the **lowest-numbered card whose
   "Depends on" cards are all ticked**.
2. Open that card in `docs/tasks/`. Read *Why* and *Acceptance criteria* so you know
   what "done" looks like.
3. Start a **new** Claude Code session on this repository (a fresh session keeps it
   focused and cheap). Copy the card's **Ready-to-paste prompt** and send it.
4. Let Claude work. It should only read and change the files the card lists. If it
   asks to change many other files, say no and ask it to explain why.
5. **Review the diff.** In the Claude Code app or on the pull request, look at each
   changed file. Ask yourself: are the changed files the ones on the card? Do the
   names make sense? You can ask Claude: *"Explain this diff in plain words."*
6. **Run the tests** (section 3). All must pass.
7. **Try it by hand**: start the app and check each acceptance criterion.
8. **Approve**: merge the pull request (or ask Claude to commit and push), then tick
   the card in `ROADMAP.md`.
9. If something is wrong, say exactly what you saw ("the arrow appears 20 px left of
   where I clicked when zoomed in"); that's the most useful feedback.

## 6. Glossary
| Word | Meaning |
|---|---|
| Acceptance criteria | Checklist that says when a card is done |
| Annotation | A shape drawn on a screenshot (arrow, box, blur…), stored separately from the image |
| Branch | A separate line of changes in Git |
| Burn in | Drawing annotations onto a *copy* of the image when exporting |
| Characterization test | A test that records what the code does today, so we notice if a refactor changes it |
| Commit | A saved snapshot of changes with a message |
| core / gui | The logic layer / the window layer (see section 4) |
| Diff | The list of lines added and removed |
| Migration | Code that upgrades an old `session.json` to the new format when loading |
| PR (pull request) | A request to merge a branch, where changes are reviewed |
| Qt / PySide6 | The toolkit that draws windows and buttons |
| Refactor | Reorganising code without changing what it does |
| Session | One folder of screenshots plus `session.json` |
| Shim | A tiny file that keeps an old import name working after code moved |
| Test / pytest | Code that checks code; the program that runs those checks |
| venv | Private folder with this project's packages |
