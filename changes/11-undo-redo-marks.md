## Changelog
- **Undo / redo for marks:** Ctrl+Z, Ctrl+Y (or Ctrl+Shift+Z) and two small buttons step the marks of the current step back and forward. Covers add, clear, move and delete; each step has its own history (up to 100 edits, kept in memory only).

## Learning
Undo with snapshots (card 11)
Before each edit, `Document.record_snapshot` saves a copy of the step's marks in `history.History`. Undo swaps the
current marks for the last copy and keeps the current ones for Redo; a new edit empties the Redo list.
Card 10's `restyle_annotation` must call `self.record_snapshot(step_id)` first. If it was not on main when this was written, add that one line there after merging.
