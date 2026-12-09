## Changelog
- **Local text recognition (engine module):** `snapdoc.ocr` reads the text in a screenshot on this PC (`available()`, `recognize()`, `OcrUnavailable`). The engine loads only on first use and is not in the installer; it comes from the optional download pack.

## Learning
Lazy imports (card 66)
A heavy library is imported inside the function that needs it, not at the top of the file. SnapDoc then starts fast and keeps working when the library is not installed.
