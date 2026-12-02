# 08 · Blur / pixelate / black-out redaction

**Why:** Evidence often contains passwords and customer data; it must be hidden before sharing (GDPR).

**Size:** S  ·  **Depends on:** card 05  ·  **Roadmap item:** Redact/blur

## Files to read
- CLAUDE.md
- src/snapdoc/imaging/annotations.py
- src/snapdoc/imaging/render.py
- src/snapdoc/gui/tools.py

## Files to change
- src/snapdoc/imaging/annotations.py (`Redact(x, y, w, h, mode='pixelate'|'blur'|'black')` + `draw_all` change)
- src/snapdoc/gui/tools.py (Redact tool via `RectTool`)

## Steps
1. Redaction needs the screenshot's pixels, but `draw()` only gets a transparent layer. Add an optional `apply(img) -> img` method on Annotation; `draw_all` first runs `apply` for annotations that have one, then draws the layer. Keep the change small and documented in the module docstring.
2. pixelate = shrink the area to 1/12 and enlarge it with NEAREST; blur = GaussianBlur(radius 12); black = solid fill. Clamp to the image bounds.
3. Tool tooltip: "Hide sensitive data; the original PNG stays in the session folder, reports contain only the hidden version."

## Acceptance criteria
- [x] Text under a redaction is unreadable in docx and pdf
- [x] The original PNG is unchanged
- [x] A redaction at the image edge doesn't crash
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_imaging.py`: pixel variance in the area drops sharply; the source image object is not modified; out-of-bounds rectangles are clamped.

## Ready-to-paste prompt
```
Work on docs/tasks/08-blur-redact.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria, update ROADMAP.md/CHANGELOG.md, and open a PR.
```
