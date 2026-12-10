## Changelog
- **Header strip:** the settings panel on the right is gone. Test case ID, Tester and Environment now sit in a thin strip above the screenshot, so the editor gets about 320 px more width. Everything else is in the Export dialog, also reachable from **⋯ › Report settings…** without exporting.

## Learning
One widget, several homes (card 82)
`ReportForm` holds the fields and the read/write logic once. The header strip moves three of its fields into one row, and the Export dialog shows the rest, so no settings logic is copied.
