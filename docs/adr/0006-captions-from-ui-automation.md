# 0006. Captions from the clicked control (Windows UI Automation)

- Status: proposed            (later "accepted" or "superseded by NNNN")
- Date: 2026-12-12
- Decided by: BA/architect session (Round 12 grooming; gap G3 in `docs/SHAREX_GAP_ANALYSIS.md`), owner accepts by merging

How to read the labels: **[Standard: source]** = written in an official document; **Confirmed** = seen in
SnapDoc's code (where); **Likely** = widely observed, not stated by an official source. This ADR was written in a
Linux container: nothing below was run on Windows. Card 110 adds a probe the owner runs on their PC first.

## Context
The owner asked (2026-12-12) that a step's caption say what the tester did, for example *Click "Add to Cart"* or
*Open the "Size" drop-down*, and that the window or page title is **no longer used** in captions.

Today:
- A hotkey capture is captioned from the front window's title: `step_flow.on_captured` calls
  `captioning.suggest_caption(title)` unless QSettings `auto_caption` is false (**Confirmed**, `gui/step_flow.py`).
- A recorder step reads "Click in <window title>" (**Confirmed**, `recorder.click_caption`).
- The recorder gets clicks from pynput's mouse listener and grabs the screen after `SETTLE_MS`
  (**Confirmed**, `gui/recorder_flow.py` `_on_click` / `_grab`).

Windows has a standard way to ask "what is at this point?" or "what has the keyboard focus?": UI Automation (UIA),
the interface screen readers use. `IUIAutomation::ElementFromPoint` returns the element at a desktop point and
`IUIAutomation::GetFocusedElement` the focused one; both can fail with `UIA_E_ELEMENTNOTAVAILABLE` when the element
disappears during the call **[Standard: [ElementFromPoint](https://learn.microsoft.com/en-us/previous-versions/dd319422(v=vs.85)),
[GetFocusedElement](https://learn.microsoft.com/en-us/windows/desktop/api/UIAutomationClient/nf-uiautomationclient-iuiautomation-getfocusedelement)]**.
Each element has a name, a control type (button, combo box, list item, edit…) and `CurrentIsPassword`
**[Standard: [get_CurrentIsPassword](https://learn.microsoft.com/en-us/windows/desktop/api/UIAutomationClient/nf-uiautomationclient-iuiautomationelement-get_currentispassword)]**.
Browsers: from Chrome 138, Chromium-based browsers on Windows answer UIA natively by default
**[Standard: Chrome for Developers, [Native UI Automation for Windows in Chromium](https://developer.chrome.com/blog/windows-uia-support-update?hl=en)]**;
Chromium builds its accessibility tree only when a client asks for it, so the very first query may be slow or
thin (**Likely**, [Chromium accessibility overview](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/accessibility/overview.md)).

## Options
**(a) Keep the window title (today).** Nothing to build. The caption says where, not what; the owner asked to drop it.

**(b) UIA through `comtypes` (chosen).** `comtypes` (MIT licence, pure Python COM) loads `UIAutomationCore.dll`
with `comtypes.client.GetModule`, which generates Python wrapper modules the first time
([comtypes](https://pypi.org/project/comtypes/)). Good: offline, no AI, every accessible app (Win32, WPF, UWP,
Chromium, Firefox); one well-known dependency, also the one pywinauto builds on. Bad: Windows-only code we own;
the generated wrappers must be made **at build time** and bundled, because a frozen app may not be able to write
them (**Likely**; known PyInstaller issues with `comtypes.gen`, see the
[PyInstaller common issues](https://pyinstaller.org/en/latest/common-issues-and-pitfalls.html) page).

**(c) The `uiautomation` package.** A friendly wrapper over comtypes (Apache-2.0). Good: less code for us. Bad:
one large module from a single maintainer, a second dependency for the few calls we need.

**(d) pywinauto.** Bad: big, pulls in pywin32, built for driving apps rather than reading one element.

**(e) Read the text around the click with the local OCR pack.** Works even on pictures. Bad: needs the 95 MB
optional pack, guesses words but not the kind of control ("button", "drop-down"), slower. A possible later
fallback, not the main path.

**(f) AI-written captions from the screenshot.** On the roadmap as opt-in only, because screenshots may hold
sensitive data. Not needed for this ask.

## Decision
1. **Option (b).** New module `src/snapdoc/element_info.py`, like `window_info.py`: Windows only, no Qt, returns
   `None` elsewhere and never raises. `element_at(x, y)` and `focused_element()` return a small `ElementInfo`
   (name, kind, the name and kind of the nearest drop-down / menu / list it sits in, is_password). The data class
   lives in `src/snapdoc/ui_element.py` so caption wording can be built and tested on any OS.
2. **Wording is data, no Qt:** `captioning.py` maps each kind to a sentence (*Click "…"*, *Open the "…" drop-down*,
   *Select "…" from "…"*, *Tick "…"*, *Click in the "…" box*). No name found → recorder: *Click here* (the click
   marker shows where); hotkey capture: an empty caption for the tester to type. The window title is not used.
3. **Privacy [Our choice]:** never read an element's value or typed text, only its name and kind. A password box is
   named "password box". A name that matches a `sensitive.DETECTORS` pattern (email, card number…) is replaced by
   its kind ("Click the link"). The source shown to the tester (`Step.extra["caption_source"]`) is saved only in
   session.json, never in exports or logs.
4. **Timing:** the recorder asks for the element **right after the click**, on a worker thread, never inside the
   mouse-hook callback: a low-level hook must return quickly or Windows skips it
   **[Standard: [LowLevelMouseProc](https://learn.microsoft.com/en-us/windows/win32/winmsg/lowlevelmouseproc)]**.
   A hotkey capture reads the focused element **before** SnapDoc shows its region overlay, where it reads the
   window title today. Each query has a 300 ms budget [Our choice]; over budget → the no-name wording.
5. **Packaging:** `comtypes` is a Windows-only dependency (`; sys_platform == "win32"`). The Windows build generates
   the UIA wrapper before PyInstaller runs and bundles it; `--self-test` checks the frozen app can load it.
6. **On/off:** the existing QSettings `auto_caption` (default on) switches the whole feature.

## Consequences
- New dependency `comtypes` (Windows only). New Windows-only module, listed in `docs/ARCHITECTURE.md`.
- Tests fake the UIA layer, so the suite still runs on Linux. Real behaviour is checked by the owner's probe
  (card 110) and the Windows build's self-test (card 111).
- Apps without accessibility names (some games, canvases, remote desktops) get *Click here*. OCR (option e) can be
  added later behind the same `ElementInfo` if testers need it.
