## Changelog
- **First-run tips:** a thin strip above the mark-up row shows three tips (capture with your region key, caption, export) until you click **Got it**. It stays hidden after that.

## Learning
Remembering "seen it" (card 90)
A first-run hint is just a yes/no flag in QSettings (`ui/first_run_done`). The widget reads it when it is built and writes it when the button is clicked, so a restart keeps the choice.
