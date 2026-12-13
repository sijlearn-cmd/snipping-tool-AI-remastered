## Changelog
- **UI Automation probe fixes:** `scripts/uia_probe.py` now stops after the requested clicks, prints each line at once, exits cleanly and ignores clicks in its own window. Controls with no name now borrow the name of their label, or of the named button/link/tab around them.
