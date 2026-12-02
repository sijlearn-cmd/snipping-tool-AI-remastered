## Changelog
- **PDF contents page and bookmarks:** with "table of contents" on, the PDF gets a "Contents" page listing every step with its real page number, plus a bookmark per step in the reader's sidebar.

## Learning
Two-pass layouts (card 35)
A contents page needs page numbers that are only known after the pages are laid out. reportlab's `multiBuild` builds the document several times until the numbers stop changing, the same trick "Page X of Y" uses with a two-pass canvas.
