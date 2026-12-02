## Changelog
- **PDF: two screenshots per page:** set "steps per page" to 2 and the PDF puts two steps on each page (an odd last step sits alone). Tall screenshots shrink to fit their half page, and status and notes still fit. One per page is unchanged.

## Learning
Keeping content together (card 33)
reportlab's `KeepTogether` wraps a heading, notes and image so they move to the next page as one block and never split. Pairing steps works by sizing each image to half the page height before building, so nothing overflows.
