# 40 · Smooth (anti-aliased) lines, arrows and circles

role: backend
depends: —
size: S

**Story:** As a tester, I want arrows, lines, ellipses and badges to have smooth edges, so that my
screenshots and exported reports look professional instead of stair-stepped.
**Role:** backend · **Size:** S · **Depends on:** — · **Type:** bug

## Background (why it's jagged)
Every mark is drawn with Pillow's `ImageDraw` in `annotations.draw_all`. The preview, the clipboard
copy and every export (Word, PDF, HTML, Markdown, JSON) all use that one function through
`render.render_step`. `ImageDraw` has **no anti-aliasing**: each pixel is either fully the mark's colour
or untouched, so any diagonal or curved edge becomes a staircase. Zooming the preview (e.g. 213 %)
makes it obvious. Qt's `QPainter.Antialiasing` cannot be used here: `imaging/` must not import Qt,
and the CLI exports without a GUI.

**Fix (our own choice; supersampling is the common, standard technique for this in Pillow):** draw the
mark layer at k× size, then shrink it back with `Image.reduce(k)` (a box average: each output pixel is
the average of a k×k block, so edges get in-between shades). Box and Highlight at whole-pixel
positions stay exactly as sharp as today, because every k×k block is all-in or all-out.

## Acceptance criteria
- [x] Given a diagonal red Line (width 4) on a white image, when it is rendered with `draw_all`, then
      pixels along its edge include in-between shades (not only pure red and pure white).
- [x] Given the same line, when rendered, then no pixel is darker than both red and white (no dark
      fringe from un-premultiplied alpha), and the pixel on the line's centre is still pure red.
- [x] Given an Arrow, Ellipse, ClickMarker and Badge, when rendered, then each has in-between edge shades too.
- [x] Given an axis-aligned Box and Highlight at whole-pixel positions, when rendered, then the output is
      pixel-identical to the old (non-smoothed) output: still crisp.
- [x] Given a mark of width w, when rendered, then it covers the same place and thickness as before
      (within 1 px).
- [x] Given a very large screenshot (e.g. 8000×4000), when the supersample factor is chosen, then it
      drops (4 → 3 → 2 → 1) so the enlarged layer stays under a named pixel budget, and a 3840×2160
      (4K) screenshot still gets at least 2×.
- [x] Given every registered annotation kind, when its numeric fields are checked, then each one is
      either scaled as geometry or explicitly listed as not geometry (e.g. `number`, `opacity`), so a
      future mark with a new size field fails this test instead of rendering at the wrong size.
- [x] Existing behaviour unchanged: no marks / only unknown marks returns the image as-is; Redact still
      changes pixels at full size before marks are drawn.
- [x] Project checks pass (ruff, ruff format, mypy, pytest), and the Windows build job stays green.

## Files to read
- CLAUDE.md
- `src/snapdoc/imaging/annotations.py` (`Annotation`, each mark's `draw`, and `draw_all`)
- `src/snapdoc/imaging/hit.py` (`moved` only: the same "copy with changed fields" pattern)
- `tests/test_imaging.py` (the `draw_all` and Redact tests, lines ~130-185, for style)
- `docs/ARCHITECTURE.md` ("Add an annotation type" recipe only)

## Files to change (max ~4)
- `src/snapdoc/imaging/smooth.py` (new, no Qt, no import from `annotations`): `SUPERSAMPLE` (4),
  `MAX_LAYER_PIXELS` (a named budget, ~32 megapixels), `GEOMETRY_FIELDS`
  (`x y w h x1 y1 x2 y2 width radius size`), `supersample_factor(size) -> int`, and
  `scaled(mark, k)` (a `dataclasses.replace` copy with every geometry field multiplied by k).
- `src/snapdoc/imaging/annotations.py` (`draw_all` only): draw `scaled(a, k)` on a k× layer, then
  `layer.reduce(k)` before compositing. When k is 1, behave exactly as today.
- `tests/test_smooth.py` (new): the tests below.
- `docs/ARCHITECTURE.md`: one line in "Add an annotation type": size/position fields must use a name
  in `smooth.GEOMETRY_FIELDS` (or be added there) so marks scale correctly when smoothed.

Also allowed (process files): `changes/40-smooth-marks.md`, and one short Gotchas line in `CLAUDE.md`.

## Steps
1. Write `tests/test_smooth.py` first (one test per acceptance line), and watch the smoothness tests fail.
2. Add `smooth.py`. `supersample_factor`: the largest of 4, 3, 2 whose `w*h*k*k <= MAX_LAYER_PIXELS`, else 1.
3. In `draw_all`: `k = supersample_factor(img.size)`; build the layer at `(w*k, h*k)`; draw each
   `scaled(a, k)`; `layer = layer.reduce(k)` if k > 1; then composite as today. Redact's `apply` still
   runs on the full-size image first, unchanged.
4. Check `reduce` on RGBA averages premultiplied colour (no dark fringe); if not, convert to `"RGBa"`
   before reducing and back to `"RGBA"` after. The no-dark-fringe test proves it either way.
5. Time `draw_all` on a 1920×1080 image with ~10 marks and note the result in the PR (it runs after each
   edit in the preview). If it is clearly slow (over ~0.3 s), lower `MAX_LAYER_PIXELS` and say so.
6. Render the sample report (`python scripts/make_sample_report.py sample-report`) and look at an arrow
   in the PDF or a PNG to confirm the edges look smooth.

## Tests to add
- `tests/test_smooth.py`:
  - `test_diagonal_line_has_in_between_shades`: proves the anti-aliasing works.
  - `test_no_dark_fringe_and_centre_stays_full_colour`: proves alpha is averaged correctly.
  - `test_curved_and_angled_marks_are_smooth` (parametrised: Arrow, Ellipse, ClickMarker, Badge).
  - `test_box_and_highlight_stay_pixel_identical`: compare against a plain one-pass `ImageDraw` render.
  - `test_mark_keeps_its_place_and_thickness`: same position and width within 1 px.
  - `test_supersample_factor_respects_budget`: 1080p → 4, 4K → ≥2, 8000×4000 → smaller, tiny budget → 1.
  - `test_every_numeric_field_is_classified`: walks `ANNOTATIONS.kinds()` and their dataclass fields.
  - `test_scaled_multiplies_geometry_only`: `number`, `opacity`, `text`, `color`, `mode` unchanged.

## Ready-to-paste prompt
```
Do card 40 (docs/tasks/40-smooth-marks.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Add the tests it names, run the project's checks, tick the acceptance criteria,
write your notes to changes/40-smooth-marks.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: smooth (anti-aliased) lines, arrows and circles (card 40)".
```
