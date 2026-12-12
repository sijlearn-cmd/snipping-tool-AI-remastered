## Changelog
- **Caption source (data only):** SnapDoc now remembers which control a caption was written from. It is kept in the session, dropped when you change the caption, and never written into any report.

## Learning
Session-only data (card 112)
Exporters read only the step fields they name, so a new key in `Step.extra` stays out of reports. A test over all five formats proves it.
