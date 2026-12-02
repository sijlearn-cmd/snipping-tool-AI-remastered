## Changelog
- The Select tool now works in the window: drag a mark to move it, press Delete to remove just that mark; both are autosaved.

## Learning
Wiring vs logic: card 09 built the parts (hit-testing, `Document` methods, preview signals); card 24 only connects
them. The editor passes the preview's signals up, and `StepFlow` turns them into `Document` edits, then saves.
