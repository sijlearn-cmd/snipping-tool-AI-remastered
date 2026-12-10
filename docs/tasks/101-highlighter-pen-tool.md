# 101 · Highlighter pen tool in the editor

role: frontend
depends: 100
size: M

**Story:** As a tester, I want the Highlight tool (H) to work like a highlighter pen, drawing where I drag, so that marking text feels like marking paper.
**Role:** frontend · **Size:** M · **Depends on:** 100 · **Roadmap item:** Round 11: owner feedback (point 4)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §4. Card 100 adds the `Marker` mark; this card lets testers draw it.

**How (our own choice; the developer may change details, not the criteria):**
- `gui/tools.py`: new `PenTool` (name `"highlight"`, so key **H**, tooltip and `TOOL_KEYS` stay): `press` starts a point list, `move` appends a point when it is ≥ 2 screenshot px from the last one, `release` returns `Marker(simplify(points), width=style.width_for_marker, color=style.highlight_colour)`. Shift held at press → straight line from the start point to the pointer (same Shift meaning as Line/Arrow; snapped to 45° with `snap_45`). It replaces `RectTool("highlight")` in `default_tools`.
- `current_path()` gives the live points so the preview can paint the stroke while dragging; `current_rect()` returns its bounds (for repaint area).
- `gui/preview.py`: while the pen is down, paint the live stroke with `QPainterPath` + `QPen(width, Qt.RoundCap, Qt.RoundJoin)` and `QPainter.CompositionMode_Multiply` at the style's opacity, so it looks like the final mark. Points are converted with the existing `to_view`.
- Width: the colour bar's width menu (`colours.uses_width`) now applies to the highlighter too; highlighter presets S 12 / M 18 / L 28 px (a real chisel tip is wide). Update `colours.uses_width("highlight")` and `WIDTH_PRESETS` if needed.
- Undo/redo, select, move, restyle and delete need no change if card 100's `hit.py` work is done (they work on any registered mark); the test proves it.
- UI_SPEC §7: Highlight row says "free-form pen; Shift = straight".

## Acceptance criteria
- [ ] Given the H tool, when the tester drags a wavy path over the preview, then a translucent stroke follows the pointer live, and on release one `Marker` mark is added (one undo step).
- [ ] Given Shift held at press, when dragging, then the stroke is a straight line (snapped to 0°/45°/90°).
- [ ] Given the colour bar, when the tester picks a highlight colour and width M, then the next stroke uses them.
- [ ] Given a drawn marker, when the tester uses Select, then it can be selected, moved, restyled and deleted, and Ctrl+Z removes it.
- [ ] Error case: given a click without dragging, then a round dot is added (a dot, not an empty mark); given a drag that leaves the image, then points are clamped to the image edge.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/tools.py (`Style`, `RectTool`, `LineTool`, `snap_45`, `default_tools`)
- src/snapdoc/gui/preview.py (mouse events, `paintEvent` lines ~205-290)
- src/snapdoc/colours.py (`uses_width`, `WIDTH_PRESETS`)
- src/snapdoc/imaging/annotations.py (`Marker`, `simplify` after card 100)

## Files to change
- src/snapdoc/gui/tools.py
- src/snapdoc/gui/preview.py
- src/snapdoc/colours.py
- tests/test_gui_tools.py (+ a few lines in tests/test_preview.py, tests/test_colours.py), docs/UI_SPEC.md §7 (one line)

## Tests to add
- `tests/test_gui_tools.py`: `test_pen_collects_points_and_returns_marker`, `test_pen_shift_straight`, `test_pen_click_is_dot`, `test_pen_clamps_to_image`, `test_pen_uses_style`.
- `tests/test_preview.py`: `test_live_stroke_painted`, `test_marker_select_move_undo`. `tests/test_colours.py`: `test_highlight_uses_width`.

## Ready-to-paste prompt
```
Do card 101 (docs/tasks/101-highlighter-pen-tool.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/101-highlighter-pen-tool.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: highlighter pen tool (card 101)".
```
