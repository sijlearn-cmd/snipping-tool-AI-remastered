# 116 · Docs for Round 12

role: docs
depends: 106-115
size: S

**Story:** As a tester (and a future developer), I want the guides to match the new window and explain smart captions, so that nobody follows old screenshots or old button names.
**Role:** docs · **Size:** S · **Depends on:** 106, 107, 108, 109, 110, 111, 112, 113, 114, 115 · **Roadmap item:** Round 12 (all)

**Why:** every Round 12 card changes what testers see. The user guide and UI spec still describe six capture buttons and window-title captions.

**How (our own choice; the developer may change details, not the criteria):**
- `docs/USER_GUIDE.md`: the New capture button and its menu, Record clicks, results on step rows (and P/F/B keys), the details panel, smart captions (what they say, the privacy rules, the on/off switch, "works best in apps that support screen readers").
- `docs/UI_SPEC.md`: a short "Round 12" section with the new toolbar order and the three-panel layout.
- `docs/ARCHITECTURE.md`: add `element_info.py` to "Windows-only code"; add `ui_element.py`, `step_details.py` where they fit.
- `CLAUDE.md`: one line each in "Where things live" for `step_details.py`, `ui_element.py` + `element_info.py`; one gotcha line: "`CaptureFlow.captured` emits `(image, ElementInfo | None)`".
- New renders with `QT_QPA_PLATFORM=offscreen python scripts/render_ui.py docs/design/round12-evidence/after` (both themes) and links to them from the UI spec.

## Acceptance criteria
- [ ] Given the user guide, then no section names a removed button (Region, Full screen, Window, Repeat or "No delay" as toolbar buttons).
- [ ] Given the user guide, then it says captions come from the clicked control, never from typed text, and how to turn them off.
- [ ] Given `docs/ARCHITECTURE.md`, then `element_info.py` is listed under "Windows-only code".
- [ ] Given CLAUDE.md, then its `captured` gotcha line matches the code.
- [ ] Given `docs/design/round12-evidence/after/`, then it holds `main-light.png` and `main-dark.png` from the new window.
- [ ] Every link in the changed docs resolves (existing link test, if any; otherwise checked by hand and said in the PR).

## Files to read
- CLAUDE.md
- docs/USER_GUIDE.md (the capture, steps and captions sections only)
- docs/UI_SPEC.md (headings only)
- the merged notes in `changes/106-*.md` to `changes/115-*.md`

## Files to change
- docs/USER_GUIDE.md
- docs/UI_SPEC.md
- docs/ARCHITECTURE.md
- CLAUDE.md
- docs/design/round12-evidence/after/ (generated PNGs)

## Tests to add
- None (docs only). Renders are generated, not tested.

## Ready-to-paste prompt
```
Do card 116 (docs/tasks/116-round12-docs.md). Follow CLAUDE.md and the playbook, and use the docs agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Run QT_QPA_PLATFORM=offscreen pytest -q (docs must not break the link and architecture tests),
tick the acceptance criteria, write your notes to changes/116-round12-docs.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: Round 12 guides and renders (card 116)".
```
