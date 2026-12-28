## Changelog
- **Decision (ADR 0007):** PDF reports will ship with their own open fonts, so names in Polish, Czech, Nepali and Chinese print properly. The fix itself is a follow-up card.

## Learning
Fonts, glyphs and shaping (card 131)
A font only has pictures (glyphs) for some letters; a missing one prints as a box. Nepali also needs *shaping*: letters join and swap places, so a program (HarfBuzz) must pick the right glyphs first. Text copied out of a PDF can look right while the page is wrong, so check the rendered page as an image.
