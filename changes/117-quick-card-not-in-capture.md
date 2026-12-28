## Changelog
- **Quick card kept out of screenshots:** SnapDoc's pop-up card now closes as soon as the next capture or a recording starts, so it no longer appears in your evidence.

## Learning
Announcing that something is about to happen (card 117)
A Qt signal can say "this is about to start", not only "this finished". `CaptureFlow.starting` fires once a capture is accepted, and the quick card closes itself on hearing it, so the capture code does not need to know the card exists. Firing it after the refusal checks matters: a capture that never happens should not remove anything.
