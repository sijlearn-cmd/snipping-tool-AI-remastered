## Changelog
- **Smaller PDF reports:** a PDF is now about the same size as the Word report with the same screenshots (before: 1.5 to 1.7 times bigger). Screenshots keep their exact pixel size.

## Learning
Copying a PNG into a PDF without unpacking it (card 62)
ReportLab normally decodes each PNG into raw pixels and compresses them again, which throws away PNG's row filters and 256-colour palette. A PDF can hold PNG data as is (Flate with a "predictor"), so we copy the compressed bytes and only describe them to the PDF. Result: same size as the PNG, no new library.
