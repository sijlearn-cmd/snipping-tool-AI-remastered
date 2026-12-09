## Changelog
- **OCR decision (ADR 0004):** text recognition will use RapidOCR, downloaded on first use (about 95 MB, pinned and hash-checked); screenshots never leave the PC. `scripts/ocr_spike.py` measures OCR engines on made-up screenshots.

## Learning
Optional downloads with pinned hashes (card 63)
A big, optional part of an app can be downloaded only when a user first needs it, so the installer stays small. Pinning each file's exact name and SHA-256 hash means the app can prove it got the same bytes the team reviewed, which blocks a tampered or swapped download.
