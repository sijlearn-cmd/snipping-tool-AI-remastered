# 08 · Annotation model in core/ stored per step in session.json

**Why:** Foundation for all markup: shapes are data, the original PNG is never touched.

**Size:** M  ·  **Depends on:** card 02

## Files to read
- CLAUDE.md
- core/session.py
- tests/test_core_session.py

## Files to change
- core/annotations.py (new)
- core/session.py (save/load annotations, version 2 + migration)
- tests/test_annotations.py (new)

## Steps
1. `@dataclass Shape(kind, points: list[tuple[float,float]], color='#E53935', width=4, text='', number=0, id=uuid)`; kinds: rect, ellipse, arrow, line, highlight, badge, text, blur. Coordinates are **image pixels**.
2. `to_dict` / `from_dict` (unknown kinds kept as-is for forward compatibility), `bounds()`, `moved(dx,dy)`.
3. Step gets `annotations: list[Shape] = []`. session.json `version` becomes 2; each step may have `"annotations": [...]`. Loading version 1 works (empty lists). Saving always writes version 2.
4. `next_badge_number(step)` helper.

## Acceptance criteria
- [ ] Old v1 sessions (e.g. samples/demo_session) load
- [ ] Round-trip of every kind is lossless
- [ ] Original PNG bytes unchanged after save
- [ ] No Qt import
- [ ] `pytest -q` passes

## Tests to add
- test_annotations.py: round-trip each kind; v1→v2 migration; bounds of arrow/line; moved(); unknown-kind tolerance.

## Ready-to-paste prompt
```
Work on docs/tasks/08-annotation-model.md in this repo (SnapDoc).
Read CLAUDE.md and only the files listed under "Files to read" on that card.
Follow its Steps, change only the files it lists, add the tests it asks for,
run `pytest -q`, tick the acceptance criteria in the card, and commit as "Card 08: Annotation model in core/ stored per step in session.json".
```
