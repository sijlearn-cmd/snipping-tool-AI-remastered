## Changelog
- **Duplicate / replace a step:** a Duplicate button copies the selected step (caption, notes, marks) right below it; Replace swaps its screenshot from a file and keeps caption, status and notes (marks are cleared if the new image has a different size).

## Learning
Copy, don't share (card 26)
A duplicated step needs its own copies of lists and dictionaries (`copy.deepcopy`). If the copy pointed at the same marks list, editing the copy would silently change the original.
