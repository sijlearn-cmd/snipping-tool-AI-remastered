# 13 · Blur / pixelate redaction

**Why:** Hide passwords, emails and customer data before sharing evidence.

**Size:** S  ·  **Depends on:** card 11

## Files to read
- CLAUDE.md
- core/render.py
- gui/preview.py — drawing handlers

## Files to change
- core/render.py (blur kind)
- gui/preview.py (enable the Blur tool — same drag as rect)
- tests/test_render.py

## Steps
1. Blur shape = rectangle; render pixelates the region (downscale to 1/12 then upscale NEAREST) and adds a GaussianBlur, clamped to image bounds.
2. Always rendered **first** so other shapes sit on top.
3. Tooltip states the original PNG is kept un-blurred in the session folder; exported reports contain only the redacted version.

## Acceptance criteria
- [ ] Text under a blur is unreadable in the export
- [ ] Original PNG unchanged
- [ ] Blur near the image edge doesn't crash
- [ ] `pytest -q` passes

## Tests to add
- Render test: variance of the blurred region drops sharply; out-of-bounds rect is clamped.

## Ready-to-paste prompt
```
Work on docs/tasks/13-blur-redact.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 13: Blur / pixelate redaction".
```
