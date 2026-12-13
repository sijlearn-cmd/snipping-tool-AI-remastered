## Changelog
- **UI Automation probe fixes:** `scripts/uia_probe.py` now stops after the requested clicks, prints each line at once, exits cleanly and ignores clicks in its own window. Controls with no name now borrow the name of their label, or of the named button/link/tab around them.
- **Check-box captions:** the tick state is read after the click (about 0.5 s later, as measured on Windows with Chrome), so a box that is unticked now gets "Untick" and one that is ticked now gets "Tick". The recorder must wait about 0.5 s before asking.
