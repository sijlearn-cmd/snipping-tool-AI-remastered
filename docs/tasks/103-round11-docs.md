# 103 · Docs for Round 11 (owner feedback)

role: docs
depends: 92-102
size: S

**Story:** As a tester, I want the User Guide to show the highlighter pen, the Spectrum blue theme and template, and what to do if text recognition won't start, so that I can use the new features without asking.
**Role:** docs · **Size:** S · **Depends on:** 92-102 · **Roadmap item:** Round 11: owner feedback (all)

## Acceptance criteria
- [ ] USER_GUIDE: highlighter pen (drag, Shift for straight, width), the shield button, Spectrum blue theme and template, and a "Text recognition won't start" section (folder `%LOCALAPPDATA%\SnapDoc\ocr\1\`, delete it and click Download again, the CI-checked pack).
- [ ] DEVELOPER_GUIDE: the `Marker` mark (points, multiply, simplify) and the OCR unpack step, with links to cards 93 and 100.
- [ ] CLAUDE.md: one gotcha line each for the OCR `site/` folder and `POINT_FIELDS` in `smooth.py`.
- [ ] Every link works; plain words; no screenshots with real personal data.

## Files to read
- CLAUDE.md, docs/OWNER_FEEDBACK_2026-12-10.md, the merged cards' `changes/*.md`

## Files to change
- docs/USER_GUIDE.md
- docs/DEVELOPER_GUIDE.md
- CLAUDE.md

## Ready-to-paste prompt
```
Do card 103 (docs/tasks/103-round11-docs.md). Follow CLAUDE.md and the playbook, and use the docs agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Tick the acceptance criteria, write your notes to changes/103-round11-docs.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: Round 11 owner feedback guides (card 103)".
```
