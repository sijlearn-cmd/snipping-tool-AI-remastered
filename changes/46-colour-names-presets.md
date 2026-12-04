## Changelog
- **Colour names and presets (data only):** `snapdoc.colours` now names every palette colour, says which palette each tool uses, which tools take a width, and offers the Thin/Medium/Thick/Extra thick width presets. Nothing visible changes until card 47.

## Learning
Plain data outside the GUI (card 46)
Names, palettes and width presets are constants and tiny functions in a module that never imports Qt, so they can be tested without a window; the GUI just reads them.
