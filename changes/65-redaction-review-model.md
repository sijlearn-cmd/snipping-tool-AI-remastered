## Changelog
- **Redaction review model:** suggested redactions are held in memory (`Review`), accepted or dropped one by one, and added as black Redact marks in one undo step; the found text is never saved to session.json.

## Learning
Keep sensitive data out of the saved file (card 65)
The found text lives only in a `Review` object in memory. Accepting turns each proposal into a plain black rectangle mark, so `session.json` holds coordinates, never the text. Black is used because pixelate and blur keep some of the original pixels.
