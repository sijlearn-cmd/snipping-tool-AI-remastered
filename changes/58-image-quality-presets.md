## Changelog
- **Image quality presets (data only):** `ReportSettings.image_quality` (Original, High, Full size compact, Standard) and `export/image_quality.py` can shrink screenshots to about a quarter of their size. Exporters and controls follow in cards 59 and 60.

## Learning
Palette PNGs (card 58)
A PNG with at most 256 colours ("P" mode) is much smaller than a full-colour one, and screenshots have few distinct colours, so quantizing barely changes how they look. Dithering is off because its noise makes PNGs bigger.
