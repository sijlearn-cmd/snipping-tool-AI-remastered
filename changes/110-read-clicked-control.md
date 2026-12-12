## Changelog
- **Read the clicked control (Windows):** SnapDoc can now ask Windows which control is under a click or has the keyboard focus (name, kind, drop-down it sits in, check-box state) so a later card can write the caption. Never reads typed text; a password box is reported without its name. `scripts/uia_probe.py` lets you try it.

## Learning
Asking Windows what is on screen (card 110)
UI Automation is the interface screen readers use to ask an app "what control is here?". SnapDoc asks on a short-lived thread with a 0.3 s limit, so a slow app can never freeze it, and tests use a fake answer so they run on any computer.
