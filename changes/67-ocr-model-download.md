## Changelog
- **OCR file download (engine only):** `snapdoc.ocr_models` downloads the optional text-recognition files (about 95 MB) once, checks each one's SHA-256, and tells the tester which host and folder to use if the network is blocked. No screen for it yet.

## Learning
Checking a download before trusting it (card 67)
A file is saved under a temporary name first, and its SHA-256 fingerprint is compared with the one we pinned. Only a match is renamed into place, so a damaged or swapped file never gets used.
