## Changelog
- With the Select tool, clicking a colour swatch or changing the width now restyles the selected mark (autosaved); with nothing selected it only changes the next mark. The colour bar shows the selected mark's colour and width.

## Learning
Signals as a one-way street: the colour bar only announces a pick (`colourPicked`, `widthPicked`); the editor decides whether a mark is selected; `StepFlow` asks `Document.restyle_annotation` to change it. `restyle_annotation` uses `dataclasses.replace` and only touches fields the mark actually has, so a Highlight (colour, no width) ignores a width change.

## Notes
- Deviation from the card's file list: `gui/step_flow.py` got one small handler (`on_annotation_restyled`), because the GUI may only change data through `Document` and that is where the editor's signals become edits.
- Highlight swatches only restyle a selected Highlight; the other swatches never do.
