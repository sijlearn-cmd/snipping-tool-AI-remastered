## Changelog
- **Remember report details:** tester, environment, header and footer are now remembered between app runs, so New session pre-fills them. Title and watermark are never remembered.

## Learning
Saving on autosave (card 25)
The session controller already saves after every edit, so it also copies the few "keep for next time" fields into QSettings (`report_defaults/...`). A new session with nothing open reads them back.
