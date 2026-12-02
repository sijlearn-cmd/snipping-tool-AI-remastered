## Changelog
- **JSON export:** export a report as a `.json` file plus an `images/` folder, for scripts and other tools to read (format: ADR 0002, schema version 1). Marks are counted, never written out, and no host name, user name or file paths are included.

## Learning
Writing a file atomically (card 37)
The exporter writes to `report.json.tmp` and then renames it with `os.replace`, so a program reading the file never sees a half-written one, and a failed export leaves no partial file.
