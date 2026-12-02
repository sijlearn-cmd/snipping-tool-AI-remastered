## Changelog
- **Report layout controls:** the settings panel now has Cover page, Table of contents, Screenshots per page (1 or 2) and a Logo picker (Choose… / Clear); a bad logo file shows a short warning instead of a dialog.

## Learning
Inline warnings instead of pop-ups (card 36)
When a user picks a bad file, a small red label under the button is calmer than a modal dialog, and it can't freeze automated tests. The choice is validated with the same `logo_file` helper the exporters use, so the form and the report agree.
