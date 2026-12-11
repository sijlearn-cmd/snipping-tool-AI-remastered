# 100 · Free-form highlighter stroke (the mark, no Qt)

role: backend
depends: —
size: M

**Story:** As a tester, I want a highlight that follows my hand like a real highlighter pen, so that I can mark a word, a line of text or an odd-shaped area instead of only a rectangle.
**Role:** backend · **Size:** M · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 4)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §4. Today `Highlight` is a filled rectangle. Snagit's Highlighter and the Windows Ink highlighter draw a free-form, flat-tipped stroke where text under it stays black and overlaps don't get darker **[Best practice]**. This card adds the mark as data; card 101 adds the pen tool.

**How (our own choice; the developer may change details, not the criteria):**
- `imaging/annotations.py`: new `@ANNOTATIONS.register` dataclass `Marker`, `kind = "marker"`, fields `points: list[tuple[int, int]]` (screenshot pixels), `width: int = 18`, `color: str = "#FFEB3B"`, `opacity: float = 0.45`.
- **Drawing like real ink:** a highlighter colours the page *under* it, so black text stays black. Draw the whole stroke once at full strength on its own `L` (mask) layer: `ImageDraw.line(points, width=w, joint="curve")` plus round caps (circles at both ends); then **multiply** the colour into the screenshot through that mask at `opacity` (Pillow `ImageChops.multiply`). Because it is one mask, crossing parts of the same stroke are not darker. Multiply needs the screenshot's pixels, so implement it in `apply(img)` (like `Redact`), which `draw_all` already runs first. **[Standard: "multiply" blend mode, W3C Compositing and Blending Level 1]**
- `imaging/smooth.py`: `scaled()` must also scale `points` (a list, not a number); add a small `POINT_FIELDS = ("points",)` and handle it. `apply()` gets the real-size image, so it doesn't need supersampling; draw the mask at 4x and shrink it for smooth edges (same idea as `draw_all`).
- **Keep files small:** `simplify(points, tolerance=1.5)` (Ramer-Douglas-Peucker, a standard line-simplification algorithm) so a long stroke saves tens of points, not thousands. Pure function in `annotations.py` or a new `imaging/stroke.py` if `annotations.py` would pass ~350 lines.
- `imaging/hit.py`: `bounds()` = points' bounding box grown by width/2; `_hits()` = near any segment within width/2 + tolerance (reuse `_near_segment`); `moved()` shifts every point.
- Old `Highlight` (box) marks stay registered and draw as today, so old sessions open unchanged.

## Acceptance criteria
- [x] Given a `Marker` with 3 points on a white image, when `draw_all` runs, then pixels along the path are yellow-ish and pixels 30 px away are white.
- [x] Given black text under the stroke, then those pixels stay black (multiply), not grey-yellow.
- [x] Given a stroke that crosses itself, then the crossing pixel has the same colour as a single-pass pixel.
- [x] Given a session with a marker, when saved and loaded, then the points, width, colour and opacity come back identical; an old session with box highlights loads and draws as before.
- [x] Given 1000 points along a nearly straight line, when `simplify` runs, then fewer than 20 points are kept and both ends are kept.
- [x] Given a marker, then `hit_test` finds it on the stroke and not 40 px away; `moved` shifts every point; `scaled(marker, 4)` multiplies points and width by 4 (the `GEOMETRY_FIELDS` test still passes).
- [x] Error case: given a marker with 1 point (a click), then it draws a round dot; with 0 points it draws nothing and doesn't crash.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/imaging/annotations.py (`Highlight`, `Redact`, `draw_all`)
- src/snapdoc/imaging/smooth.py
- src/snapdoc/imaging/hit.py

## Files to change
- src/snapdoc/imaging/annotations.py (or new `imaging/stroke.py`)
- src/snapdoc/imaging/smooth.py
- src/snapdoc/imaging/hit.py
- tests/test_imaging.py (+ a few lines in tests/test_hit.py and tests/test_smooth.py)

## Tests to add
- `tests/test_imaging.py`: `test_marker_draws_along_path`, `test_marker_keeps_text_black`, `test_marker_overlap_not_darker`, `test_marker_round_trip`, `test_old_highlight_still_loads`, `test_simplify_straight_line`, `test_marker_single_point_dot`, `test_marker_no_points`.
- `tests/test_hit.py`: `test_marker_hit_and_bounds`, `test_marker_moved`. `tests/test_smooth.py`: `test_marker_points_scaled`.

## Ready-to-paste prompt
```
Do card 100 (docs/tasks/100-marker-stroke-mark.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/100-marker-stroke-mark.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: free-form highlighter stroke mark (card 100)".
```
