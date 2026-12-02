## Changelog
- **Auto-fit button:** pick a width (default 1280) and every screenshot wider than that is shrunk in the report. Narrower ones are left alone, and the saved screenshot files never change.

## Learning
Non-destructive edits (card 27)
Auto-fit only adds a `Resize` operation to each step; the original PNG stays on disk. Exporters apply operations when they build a report, so you can change the width later or remove the operation and get the full-size image back.
