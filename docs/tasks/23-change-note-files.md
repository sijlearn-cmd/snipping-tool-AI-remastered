# 23 · One change-note file per card

**Why:** Parallel card PRs all add lines at the same spot in CHANGELOG.md, LEARNING.md and the board,
so every merge makes the other open PRs conflict. If each card writes its notes to a new file of its own,
parallel PRs that change different code never conflict.

**Status:** done  ·  **Size:** S  ·  **Depends on:** —  ·  **Roadmap item:** — (process)

## Files to read
- CLAUDE.md ("Session rules" only)
- docs/tasks/README.md ("Rules for every card" only)
- CHANGELOG.md and LEARNING.md (first 30 lines only, to see the entry format)

## Files to change
- `changes/README.md` (new: what goes in a note file, with one example)
- `scripts/fold_changes.py` (new: folds `changes/*.md` into CHANGELOG.md and LEARNING.md, then deletes them)
- CLAUDE.md (session rule: write `changes/<card>.md` instead of editing CHANGELOG.md / LEARNING.md / the board)
- docs/tasks/README.md ("Rules for every card" + the prompt line in each `todo` card)

## Steps
1. Note file format: `changes/<NN-short-name>.md` with two headings, `## Changelog` (one or more lines)
   and `## Learning` (optional concept section). Show it in `changes/README.md`.
2. `scripts/fold_changes.py`: reads every `changes/*.md` except README, in name order; adds the Changelog
   lines under the top "Unreleased" heading of CHANGELOG.md (creates it if missing) and appends the
   Learning sections to LEARNING.md with the next section number; deletes the folded files. Pure functions
   for the text work, a small `main()` for the files.
3. CLAUDE.md session rules: cards write `changes/<card>.md` and do **not** edit CHANGELOG.md, LEARNING.md
   or the board; the manager session ticks the board after merging and runs `python scripts/fold_changes.py`
   after a round.
4. In every `todo` card's ready-to-paste prompt, replace "update ROADMAP.md/CHANGELOG.md" with
   "write your notes to changes/<card>.md". (Text edit only; these card files are allowed here.)

## Acceptance criteria
- [x] Two note files fold into CHANGELOG.md and LEARNING.md in name order, and are then deleted
- [x] Folding with no note files changes nothing
- [x] CLAUDE.md and the card rules say where notes go and who edits the board
- [x] ruff, mypy and pytest pass; no file over 1000 lines, and any file this card pushes past 300 is split by job

## Tests to add
- `tests/test_fold_changes.py`: folding two notes, an empty folder, a note without a Learning section.

## Ready-to-paste prompt
```
Work on docs/tasks/23-change-note-files.md (SnapDoc). Follow CLAUDE.md's session rules.
Read CLAUDE.md, load the playbook skill (it adds no files to change), and read only the repo files under "Files to read" on that card.
Do its Steps, change only the files it lists, add the tests it names, then run
ruff check . && ruff format --check . && mypy && QT_QPA_PLATFORM=offscreen pytest -q
Tick the card's acceptance criteria and open a PR.
```
