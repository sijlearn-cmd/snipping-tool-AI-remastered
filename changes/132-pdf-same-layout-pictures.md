## Changelog
- **PDF screenshots:** two screenshots with the same layout but different colours (a green bar, then a red one) no longer show the same picture on both steps of a PDF report.

## Learning
Naming data by its content (card 132)
The PDF stores each picture once by naming it with a hash (a short fingerprint) of its content. The fingerprint
must cover everything that changes how the picture looks: with a colour palette, the pixels are only colour
numbers, so leaving the palette out gave two different pictures the same name.
