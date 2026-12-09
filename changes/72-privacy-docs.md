## Changelog
- **Docs for text recognition and sensitive data:** the User Guide has a "Find and hide sensitive data" section (what it finds, choosing and redacting, Copy text, the one-time ~95 MB download from files.pythonhosted.org, and that screenshots and text never leave the PC). Architecture has a recipe for adding a sensitive-data detector. "Find sensitive data on all steps" is marked *(coming soon)*: the menu item shows, but `RedactionFlow.steps_provider`, `goto_step` and the `allRedactionsAccepted` handler are not connected in the app yet (follow-up card).

## Learning
Write docs for what the code does today (card 72)
A user guide should promise only what works. Features still being built are marked "(coming soon)", so a tester is never told to click something that does nothing. Checking each claim against the code, not memory, keeps the guide honest.
