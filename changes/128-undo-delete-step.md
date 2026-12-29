## Changelog
- **Undo delete:** an "Undo delete" button on the step list puts deleted steps back where they were, with
  caption, result, notes and marks. After a delete the next step is selected instead of the first.

## Learning
Undo with a stack (card 128)
Each delete is remembered in memory as a list of (position, step) and pushed on a stack (last in, first out).
Undo takes the newest one off and inserts the steps at their old positions. Nothing is written to disk, so
opening or starting a session begins with an empty stack.
