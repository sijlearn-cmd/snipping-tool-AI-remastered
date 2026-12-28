## Changelog
- **Missing screenshot:** if a screenshot file is missing when a session opens, its step is now hidden but kept (caption, result, notes, marks) and comes back when the file does. Before, saving deleted it.

## Learning
Keeping data you can't show (card 122)
The app saves by writing the whole list of steps again, so anything left out of the list when
loading is deleted at the next save. Now a step whose picture is missing is set aside exactly as it
was read, remembers which steps came before it, and is slotted back in when the file is written.
The general rule: when a program can't use some data, it should pass it through, not drop it.
