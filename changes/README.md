# Change notes

Each card writes **one note file** here instead of editing CHANGELOG.md, LEARNING.md or the board.
That way parallel card PRs never conflict. After a round, the manager session runs
`python scripts/fold_changes.py`, which moves the notes into CHANGELOG.md and LEARNING.md and deletes them.

File name: `changes/<NN-short-name>.md` (e.g. `changes/13-repeat-last-region.md`).
Two headings; `## Learning` is optional. Its first line is the section title, the rest is the text.

```markdown
## Changelog
- **Repeat last region:** press F10 to capture the same screen area again.

## Learning
Remembering a setting (card 13)
QSettings stores small values between runs, so the app can reuse the last region.
```
