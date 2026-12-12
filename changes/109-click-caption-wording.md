## Changelog
- **Click caption wording:** SnapDoc can now turn a clicked control ("button named Add to Cart") into a test-step caption (Click “Add to Cart”). Names that look like personal data, and password boxes, are never written. Logic only; the capture cards use it next.

## Learning
Wording as data (card 109)
`CLICK_WORDING` is a table from kind of control to a sentence template, so changing a caption means editing a table row, not code. Names are checked with the same detectors as the sensitive-data search, so an email address never ends up in a caption.
