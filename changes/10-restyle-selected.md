## Changelog
- **Restyle the selected mark:** with the Select tool, a colour swatch or the width box now changes just the selected mark (autosaved); with nothing selected it only changes the next mark.

## Learning
Signals as a one-way street (card 10)
The colour bar only announces a pick (`colourPicked`, `widthPicked`); the editor decides whether a mark is selected; `StepFlow` asks `Document.restyle_annotation` to change it. That method uses `dataclasses.replace` and only touches fields the mark has, so a Highlight (colour, no width) ignores a width change.
