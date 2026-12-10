## Changelog
- **Export dialog with a page sketch:** a new Export dialog holds the format list, the report options and a small picture of the page that redraws as you change template, screenshots per page, cover page or watermark. Not yet wired into the Export button (card 81).

## Learning
Draw from data (card 80)
`page_sketch.sketch()` returns plain boxes in page fractions (0-1) with no Qt, so it is easy to test; the dialog only paints them. Keeping layout maths separate from painting is why the tests need no screen.
