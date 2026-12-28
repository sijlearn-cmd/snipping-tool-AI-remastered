## Changelog
- **Long notes no longer break a report:** a long error log in Expected or Actual now exports to Word
  and PDF in full. The screenshot stays readable and moves to the next page when the notes leave too
  little room (before, Word export failed and PDF drew the picture upside down). PDF now also keeps
  your line breaks, as Word did.

## Learning
Give a computed size a floor (card 121)
The picture's height was "space left after the notes". With enough notes that number went below zero.
When you subtract to get a size, decide what happens when little or nothing is left: here the picture
keeps its full size and flows to the next page.
