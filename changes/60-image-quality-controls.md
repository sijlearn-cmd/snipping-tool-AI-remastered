## Changelog
- **Image quality choice:** pick Original, High, Full size compact or Standard in Report settings or in the Export arrow menu under Quality, with an estimated file size for each.

## Learning
One source of truth for a setting (card 60)
The settings panel's drop-down and the Export menu's Quality sub-menu both edit `ReportSettings.image_quality`, and the menu always goes through the panel. The menu fills its size estimates only when it opens (`aboutToShow`), so the toolbar stays fast.
