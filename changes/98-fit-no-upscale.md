## Changelog
- **Fit keeps small screenshots sharp:** Fit no longer enlarges a screenshot that already fits; it shows it at 100 %. Big screenshots still shrink to fit, and + / the wheel still zoom in.

## Learning
Capping a value with clamp (card 98)
`fit_zoom` used a clamp (keep a number between a lowest and highest value). Changing the highest value from 8.0 to 1.0 was the whole fix: "never bigger than real size".
