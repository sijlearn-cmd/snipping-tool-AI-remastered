# 09 · Render annotations with Pillow and burn them in on export

**Why:** One renderer used for both preview and export guarantees the report matches what the tester saw.

**Size:** M  ·  **Depends on:** card 04, card 08

## Files to read
- CLAUDE.md
- core/annotations.py
- core/export/__init__.py, core/export/docx.py — only the image-insert part

## Files to change
- core/render.py (new)
- core/export/docx.py, core/export/pdf.py (use rendered copies)
- gui/preview.py (show rendered image)
- tests/test_render.py (new)

## Steps
1. `render(image: PIL.Image, shapes) -> PIL.Image` returns a **new** RGBA→RGB image. Start with rect, ellipse, line, arrow (triangle head sized from width). Unknown kinds are skipped.
2. Export: for steps with annotations, render to a temp file (tempfile.TemporaryDirectory) and pass that path to the existing image-insert code.
3. Preview: build its pixmap from `render(original, step.annotations)`.

## Acceptance criteria
- [ ] A step with a red rectangle exports with the rectangle visible in docx and pdf
- [ ] Original PNG on disk is byte-identical after export
- [ ] Steps without annotations export exactly as before
- [ ] `pytest -q` passes

## Tests to add
- test_render.py: pixel checks (a red pixel on the rect edge, untouched pixel elsewhere); source image not mutated; arrow head drawn.

## Ready-to-paste prompt
```
Work on docs/tasks/09-annotation-render-export.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 09: Render annotations with Pillow and burn them in on export".
```
