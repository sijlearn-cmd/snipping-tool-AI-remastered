## Changelog
- **Guides for Round 12:** the user guide now describes the New capture button and its menu, Record clicks, the three panels and the Pass / Fail / Blocked buttons, and has a Smart captions section (where the words come from, the privacy rules and how to turn them off with ⋯ > Captions from clicks). The UI spec and architecture notes now cover Round 12 too.

## Learning
Check the docs against the running app (card 116)
A guide that names a button which no longer exists sends testers looking for something that is not there, so every sentence should be checked against the code or the screen before it is written. The renders in `docs/design/round12-evidence/` are made from the real window, which makes them the best check: they showed two layout problems (cut-off labels and an overlap) that no unit test would catch.

## Notes for the manager
- Known layout issues, listed in `docs/UI_SPEC.md` §11 as notes only (no fix): "Record clicks" and "Export report" are cut at 1280 px. In the details panel, the "Result" label overlaps the third line of a three-line caption (the brief said second line; the render shows the third).
- Card 107 (Pass / Fail / Blocked buttons on rows) has no change note. It was checked in code: `RESULT_BUTTONS` and `STATUS_KEYS` in `gui/step_list.py`.
- The docs were checked against the code, not run on Windows. The Smart captions text relies on `gui/capture_flow.py`, `gui/step_flow.py`, `gui/recorder_flow.py` and `src/snapdoc/captioning.py`.
- The session file does keep the caption source: `session.py` writes `Step.extra` as it is, so `caption_source` is in `session.json`. The guide says so and says no report includes it. The brief said "never in session.json".
- Off Windows, *Record clicks* still writes "Click here" (the lookup returns None, and `captioning.click_caption(None)` gives that text). The brief said captions are empty there. Hotkey captures and SnapDoc's own buttons are empty.
- A password box's name is never written, but its caption is "Click in the password box", so the guide says that.
- `CLAUDE.md` gotcha "Capture caption pre-fill: `captioning.suggest_caption`" is stale: `suggest_caption` (window title) is called only by tests now. Not edited, since the brief limited CLAUDE.md to the captured line and the file table.
- `docs/ARCHITECTURE.md` "Windows-only code" said "Two modules" above three bullets. It now says four, with `element_info.py`.
