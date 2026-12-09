## Changelog
- **Report form as flat cards:** the report settings now live in a reusable `ReportForm` widget, drawn as flat cards with one border each; the settings panel uses it, and the Export dialog can reuse it next.

## Learning
Reusable widgets by composition (card 79)
A widget that does one job (the report form) can be built once and placed inside other widgets, like the settings panel or a dialog. The panel keeps its old names by passing them on to the form, so nothing that used the panel has to change. A `sections` argument lets each place show only the rows it needs.
