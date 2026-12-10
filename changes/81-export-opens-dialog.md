## Changelog
- **Export opens the Export dialog:** clicking Export (or choosing a format) now shows the Export dialog first, with the last format selected. Press OK to see the save dialog; Cancel changes nothing. Options you change there (such as Watermark) update the side panel too. "Re-export at Standard" skips the dialog.

## Learning
Passing a callback (card 81)
`run_export` doesn't know about the main window, so the window hands it a function (`on_settings_changed`). The export code calls it when the dialog changed the settings, and the window refreshes its own panel. This keeps the export code free of window details.
