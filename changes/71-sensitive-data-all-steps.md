## Changelog
- **Find sensitive data on all steps:** the mark-up ⋯ menu can check every step in one go (progress "Checking step 3 of 5…" with Cancel), then shows "Sensitive data: 4 found on 2 of 5 steps" with Redact all selected, Next step › and Dismiss. Toggles are kept per step; Redact all selected adds black marks to every step as one undo step each.

## Learning
Do slow work one piece at a time off the UI thread (card 71)
The all-steps search reads one step, waits for the answer signal, then starts the next. The window stays responsive, progress is easy to show, and Cancel just ignores any answer that arrives late.
