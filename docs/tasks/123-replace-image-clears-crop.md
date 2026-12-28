# 123 · Replacing a screenshot clears a crop that no longer fits

role: backend
depends: 122
size: S

**Story:** As a tester who replaces a step's screenshot, I want the old crop dropped when the size differs, so that the new picture isn't cut to a sliver.

**Why:** Bug B2, reproduced: `Document.replace_image` clears marks but keeps `operations`; a 500 x 400 picture became 1 x 1 pixel.

## Acceptance criteria
- [ ] Given a cropped step, when its image is replaced by one of another size, then the crop is removed and the whole new picture shows.
- [ ] Given a replacement of the same size, then crop and marks stay.
- [ ] Given another size, then caption, result, notes and position stay.
- [ ] Each new test was seen to fail before the change (say so in the PR).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/document.py (`replace_image`)
- tests/test_document.py

## Files to change
- src/snapdoc/document.py
- tests/test_document.py

## Tests to add
- `test_replace_other_size_drops_crop`, `test_replace_same_size_keeps_crop`.

## Ready-to-paste prompt
```
Do card 123 (docs/tasks/123-replace-image-clears-crop.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/123-replace-image-clears-crop.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: replacing a screenshot drops the old crop (card 123)".
```
