## Changelog
- **PDF logo and cover page:** the PDF report now shows your logo in the header of every page, and with "cover page" on, page 1 becomes a branded cover (large logo, title, summary, description) with no header, footer or page number.

## Learning
Two-pass drawing for headers (card 30)
The PDF canvas draws headers and footers after the whole document is laid out, so it can print "Page X of Y". The logo uses the same pass. Page numbers count the cover as page 1, so step 1 shows "Page 2 of N". Missing or broken logo files are skipped, never an error.
