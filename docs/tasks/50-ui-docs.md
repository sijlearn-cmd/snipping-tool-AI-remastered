# 50 · Docs for the new UI: User Guide, recipes, CLAUDE.md

**Why:** Cards 40-49 change what testers see and how developers add buttons, tools and colours, but they
leave the docs alone so parallel PRs don't conflict. This card brings the docs up to date in one go.

**Status:** todo  ·  **Role:** frontend  ·  **Size:** S  ·  **Depends on:** 40-49  ·  **Roadmap item:** UI revamp

**Story:** As a tester reading the User Guide, I want it to match the new toolbar, tool keys and colour
picker, so that the screenshots and steps I follow are right.

## Acceptance criteria
- [ ] Given the User Guide, when a tester reads "Capturing", "Working with steps", "Marking up screenshots", "Export" and "Keyboard shortcuts", then each describes the new layout: capture-options menu, step-list header, one-row tools with their letter keys (table), colour and width pop-overs, the Export split button, and Theme under ⋯
- [ ] Given the "Keyboard shortcuts" section, then it lists V, R, E, L, A, H, N, T, O, C and Esc, and says they work while the editor has focus and not while typing
- [ ] Given `docs/ARCHITECTURE.md`, then the recipe "Add a toolbar button" matches the new `ActionSpec` fields (`group`, `align_right`, `menu`), and there are short recipes "Add a theme colour or text role" and "Add a mark-up tool key" (`markup_bar.TOOL_KEYS`)
- [ ] Given `CLAUDE.md`, then its file table lists `gui/markup_bar.py` and `gui/tool_icons.py`, its theme gotcha mentions tokens, roles and the colour guard test, and every "add to CLAUDE.md" line from `changes/40-*.md` … `changes/49-*.md` is folded in (briefly)
- [ ] Given `docs/design/`, then the mockup PNGs are kept and the User Guide links the light one as "what the window looks like"
- [ ] `scripts/fold_changes.py` still runs on the change notes (no format change); ruff and pytest pass (docs only)

## Files to read
- CLAUDE.md, docs/UI_SPEC.md (§4, §7, §8)
- changes/40-*.md … changes/49-*.md (the lines each card left for the docs)
- docs/USER_GUIDE.md (the five sections named above only)
- docs/ARCHITECTURE.md (Recipes only)

## Files to change
- docs/USER_GUIDE.md
- docs/ARCHITECTURE.md
- CLAUDE.md

## Steps
1. Plain words for testers; one short table for the tool keys.
2. Don't edit CHANGELOG.md, LEARNING.md, ROADMAP.md or the board (the manager session does that after merging).

## Tests to add
- None (docs only). Run the checks to be sure nothing else changed.

## Ready-to-paste prompt
```
Do card 50 (docs/tasks/50-ui-docs.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the repo files in the card's "Files to read"; change only its "Files to change".
Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/50-ui-docs.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: User Guide and recipes for the new UI (card 50)".
```
