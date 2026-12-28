# 131 · ADR 0007: PDF text in any language

role: architect
depends: —
size: S

**Story:** As a tester who types names in Nepali, Chinese, Polish or Czech, I want them readable in the PDF.

**Why:** Bug B3, reproduced: the PDF uses built-in fonts, so those letters print as black squares. The fix needs a design choice first.

## Acceptance criteria
- [ ] `docs/adr/0007-pdf-fonts.md` compares: bundling an open font, using fonts already on Windows, and a mix; with installer size, licence, and what happens on Mac and Linux.
- [ ] It says whether Devanagari (Nepali) shaping works with the PDF library, proven with a small script whose output was looked at.
- [ ] It recommends one option and ends with the follow-up card's files and criteria.
- [ ] If the owner has to choose, the PR title starts with "Owner decision needed".

## Files to read
- CLAUDE.md
- src/snapdoc/export/pdf_export.py (fonts)
- src/snapdoc/export/templates.py (`font_pdf`)
- packaging/snapdoc.spec
- docs/adr/0004-local-ocr.md (format)

## Files to change
- docs/adr/0007-pdf-fonts.md (new)

## Tests to add
- None (a document).

## Ready-to-paste prompt
```
Do card 131 (docs/tasks/131-adr-pdf-fonts.md). Follow CLAUDE.md and the playbook, and use the architect agent (architect role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the ADR; change no code.
tick the acceptance criteria, write your notes to changes/131-adr-pdf-fonts.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: ADR 0007 PDF fonts (card 131)".
```
