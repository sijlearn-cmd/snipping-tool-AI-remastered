## Changelog
- **Caption source:** SnapDoc can now remember which control an auto-written caption came from. It is kept in the session only and never appears in Word, PDF, HTML, Markdown or JSON reports.

## Learning
Keeping data out of reports (card 112)
A new key in `Step.extra` is saved in session.json, but exporters read only the keys they name, so it stays private. A test over all five formats proves it, so a later change can't leak it by accident.
