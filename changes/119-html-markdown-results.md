## Changelog
- **Results in HTML and Markdown reports:** each step now shows Pass / Fail / Blocked, Expected and Actual, as the Word and PDF reports do.

## Learning
Escaping depends on where text lands (card 119)
The same note needs different protection in each format. HTML needs `<` and `&` written as entities and `<br>` for a new line. Markdown also reads the start of a line: `- ` makes a list and `1.` a numbered one, so those get a backslash, and lines need a blank line between them or they merge into one paragraph.
