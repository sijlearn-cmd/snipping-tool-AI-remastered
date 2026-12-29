## Changelog
- **PDF text in any language:** names and notes in Nepali, Hindi, Chinese, Polish, Czech, Vietnamese, Greek and
  Cyrillic are now readable everywhere in a PDF report: title, captions, notes, contents page, header, footer and
  watermark. PDFs now use the Noto Sans font, so line breaks may move a little. The app is about 16 MB bigger.
- **Long watermarks fit:** a watermark wider than the page is made smaller, so it stays on one line inside the page.
- **Letters SnapDoc can't draw** (such as Korean or Arabic) print as a white box, and the log names the script.
- **Known limit:** Nepali looks right on the page, but searching or copying it from a PDF is unreliable.

## Learning
Fonts, glyphs and shaping (card 133)
A *glyph* is one drawn shape in a font. In English one letter is one glyph, but in Nepali letters join and swap places,
so "क् + ष" becomes one new shape. Working out the shapes is called *shaping*; the HarfBuzz library (`uharfbuzz`) does it,
as it does in Chrome. No single font has every letter, so SnapDoc cuts text into *runs* and picks a font for each:
Noto Sans for "Step 1", Noto Sans Devanagari for "नेपाली", Noto Sans SC for "中文". The test reads the drawn shapes back
from the PDF, because text copied out of a shaped word is not reliable.
