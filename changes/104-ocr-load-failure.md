## Changelog
- **Text recognition repair:** if the text-recognition files are found but fail to start, Find sensitive data (one step or all steps) and Copy text now open the setup dialog with a "needs repair" message and a button to download the files again. If the repair fails too, you see one clear message and no loop.

## Learning
Found is not the same as working (card 104)
`ocr.available()` only checks that a module can be found; it never loads it, so it stays cheap. A half-broken install passes that check and fails later, when the engine really starts. The fix is to handle the failure where it happens (the worker reports "unavailable") and send it to one shared helper, `ocr_setup.offer_repair`, so the three callers do not each invent their own error handling.
