# ShareX gap analysis and market research (December 2026)

- Status: accepted (owner's answers in §8, 2026-12-09). Written by a BA session on 2026-12-09.
- Input: the ShareX README (`develop` branch, read 2026-12-09), web research (sources in §9), SnapDoc's
  [ROADMAP.md](../ROADMAP.md), [FEATURE_IDEAS.md](FEATURE_IDEAS.md), a look at the code, and pictures of the
  current window made with `scripts/render_ui.py`.
- Output: what ShareX has that SnapDoc lacks, which gaps are worth building, how to build each one **better
  than ShareX** for testers, a UI review, and a proposed order. Task cards are **not** written yet: that is the
  next BA session, one round at a time (`docs/tasks/`).

**Labels** (same as UI_SPEC.md): **[Standard]** = a published standard or the platform owner's official
guidance. **[Best practice]** = well-supported advice, not a rule. **[Our choice]** = a SnapDoc decision
another team could make differently. **Confirmed** = checked in this session. **Reported** = from news or
third-party sites, not checked in the app. **Likely** = read from the code or an offscreen render, not yet
seen on Windows.

---

## 0. Summary

1. **ShareX just modernised.** ShareX 22 (October to November 2026) is the biggest update in its 19 years: a
   rewritten UI, built-in screen recording up to 120 fps without FFmpeg, and local AI text recognition
   (PaddleOCR, 100+ languages). It is free and open source, so it is the bar every Windows capture tool is now
   measured against. *(Reported, §9.)*
2. **SnapDoc still wins on test evidence.** ShareX has no steps, no Pass/Fail, no expected vs actual, no
   report. SnapDoc has all of that, five export formats, a click recorder and report templates. Keep that lead;
   don't try to copy ShareX's 80+ tools.
3. **12 gaps are worth building** (ranked in §4). The top five: **custom hotkeys** (SnapDoc's F8-F11 and
   Shift+F10 also trigger the app under test: browser full screen, debugger keys, the Windows context-menu key), **a post-capture quick bar and
   mini mode**, **smart click captions** ("Click 'Sign in' button", like the old Steps Recorder), **a better
   region picker** (magnifier, snap to a window or control, mouse pointer), and **local text recognition with
   one-click sensitive-data redaction**. Then: short video clips with "instant replay", scrolling capture,
   before/after compare.
4. **Why SnapDoc looks outdated** (§5): a large always-open form takes a quarter of the window, toolbar labels
   get cut off, a blank strip stays when settings are folded, boxed group frames look like an old database form,
   and everything except capture happens in the main window. Fixes are mostly small.
5. **Don't build:** uploaders and share links, URL shorteners, photo/pixel editors, background remover, image
   effects on evidence, video converters, system tools (§6).

## 1. Method

1. Read the ShareX README and list every feature it names (about 85 items in 9 groups).
2. Mark each one for SnapDoc: **Have**, **Partly**, **Gap** or **Skip** (out of scope or no value for testers).
3. For each gap, research how ShareX and 3-4 other tools do it, and what users complain about.
4. Score each gap: value to testers (1-5), how many rivals have it, effort (S/M/L, as in ROADMAP.md), risk.
   Order by value first, then effort, and put what unblocks other work first (playbook `grooming.md` §6).
   This is a simple value-versus-effort ranking **[Best practice]**, not a formal method like RICE.
5. Render the real window (light, dark, settings folded) and compare it with 2026 tools for the UI review.

## 2. Market snapshot (December 2026)

| Product | Price | Platform | What matters for SnapDoc |
|---|---|---|---|
| **ShareX 22.x** | Free, open source (GPL-3.0) | Windows | New UI (sidebar, themes, rebuilt floating capture bar), native recording, local PaddleOCR, scrolling capture, 80+ tools. Devs warned 22.0 is "significantly less stable". *(Reported)* |
| **Snagit 2026** | About $39/year individual; subscription-only since 2025 | Windows, Mac | Step Capture (clicks to step guide), Smart Redact (finds emails, cards, faces...), refreshed colours and icons, recordings go to Camtasia Online. |
| **Windows Snipping Tool** | Free, built in | Windows 11 | Text Extractor (OCR), GIF export of recordings (first 30 s), colour picker. No scrolling capture, no steps. |
| **Greenshot 1.3** | Free | Windows | Slow development; still a classic look. |
| **Flameshot 13** | Free | Win/Linux/Mac | Qt6 port, CLI on Windows, **secure pixelation** that never uses the original pixels. |
| **CleanShot X** | Paid | Mac only | Sets the modern bar: Quick Access Overlay after each capture, scrolling capture, backgrounds. |
| **Snipaste / PixPin** | Free + paid tiers | Windows | Pin a screenshot on top of other windows; PixPin adds local text detection and Smart Eraser. |
| **Scribe / Tango** | About $13-25 / $15-22 per user per month | Browser + desktop, cloud | Click-to-guide with AI text; cloud sharing. Too costly and cloud-bound for many test teams. |
| **Browser QA evidence extensions** (EvidenceKit, Stepture, Captain Capture, AutoEvidence...) | Mostly free | Chrome/Edge only | Already do Pass/Fail and Word export **for web pages**. They can't capture desktop apps. |
| **Jam.dev** | Free, Team about $10 | Chrome only | "Instant replay" of the last ~2 minutes (DOM, not video), console and network logs, share links. |
| **Test Evidence Suite** (testevidence.com) | Commercial | Windows | Aimed at regulated industries: records keys and clicks with screenshots to Word/PDF. |

**Market size:** estimates for 2025 range from about $2.1 billion (screen recording only) to $10.8 billion
(all screen capture), growing 8-18% a year. Publishers define the market differently, so read it as "growing
steadily", not as a number to plan on. *(Reported.)*

**Trends that matter:**
1. **Local AI.** Text recognition and redaction now run on the PC (ShareX PaddleOCR, PixPin), because
   screenshots hold private data. Cloud processing is a reason teams say no.
2. **Steps and video are merging.** Snagit turns Step Captures into videos; ShareX made recording native.
3. **Everyone refreshed their UI in 2026** (ShareX 22, Snagit 2026). Old-looking tools lose the first minute.
4. **Subscription fatigue.** Snagit went subscription-only; Scribe/Tango charge per seat. Free tools gain.
5. **Browser extensions own web-only evidence.** A desktop app's edge is **any app**: desktop, Citrix, SAP GUI,
   installers, Office, Electron apps.
6. **Steps Recorder is deprecated** and Microsoft names no click-to-document replacement (it points to Snipping
   Tool, Clipchamp and Game Bar, which only record video).

**SnapDoc's lane [Our choice]:** *the private, desktop test-evidence recorder for Windows: any app, not just the
browser, nothing leaves the PC, and a report a lead can sign.*

## 3. ShareX vs SnapDoc, feature by feature

Grouped as in the ShareX README.

| ShareX feature | SnapDoc today | Verdict |
|---|---|---|
| **Capture** | | |
| Full screen, active window, region, last region | F9, F11, F10, Shift+F10 | Have |
| Active monitor | Full screen with a screen choice in capture options | Have |
| Custom region (fixed coordinates) | Repeat last region covers the need | Skip |
| Capture delay | Delay in capture options | Have |
| Region picker: magnifier, crosshair, snaps to the window under the mouse | Plain drag rectangle | **Gap** (G5) |
| Scrolling screenshot | Roadmap, no card | **Gap** (G7) |
| Screen recording, GIF recording | Roadmap Phase 4 | **Gap** (G6) |
| Auto capture (every N seconds) | Recorder captures on each click (better for steps) | Partly; interval capture is low value |
| Include the mouse pointer | Not captured | **Gap** (G5) |
| **After capture** | | |
| Copy to clipboard, save to file, open in editor | Ctrl+C on a step, autosaved PNGs, main window | Have |
| Show in Explorer | No "open session folder" | Gap, tiny (add to ⋯ menu) |
| OCR (recognise text) | None | **Gap** (G4) |
| Upload, print, scan QR code, run an external action | None | Skip (scope, or low value) |
| **Annotation and image editor** | | |
| Rectangle, ellipse, line, arrow, text, step numbers, highlight, blur, pixelate, crop | All ten tools, letter keys, undo | Have |
| Freehand pen, speech balloon (callout) | None | **Gap** (G9) |
| Magnify area, spotlight | None | **Gap** (G9) |
| Smart eraser, cut out (remove a strip) | None | **Gap** (G9) |
| Insert image, emoji, cursor; clone | None | Skip (pointer is covered by G5) |
| Background, beautifier, 200+ image effects | None | Skip: changes the evidence (§6) |
| Layered photo editor, pixel-art editor | None | Skip |
| **Sharing** | | |
| Upload to many hosts, custom uploaders, URL shortener, share QR | None | Skip (owner's scope decision, 2026-12-02) |
| **Tools: screen and colour** | | |
| Colour picker, screen colour picker | Colour pop-over for marks only | **Gap** (G5, magnifier shows the colour) |
| Ruler | None | **Gap** (G12) |
| Pin to screen | None | **Gap** (G11) |
| Mouse highlighter | Green click marker in recorder steps | Partly (clips need it, G6) |
| **Tools: images** | | |
| Image comparer | None | **Gap** (G8) |
| Image combiner | 2 screenshots per page in reports | Partly |
| Resizer, converter, viewer, watermark | Auto-fit, image quality presets, preview, report watermark | Have |
| Background remover, icon converter, splitter, thumbnailer, beautifier, effects | None | Skip |
| **Tools: video** | | |
| GIF maker, GIF/video trimmer | None | Part of G6 (trim only) |
| Video converter, player, thumbnailer | None | Skip |
| **Tools: data, text, system** | | |
| Hash checker | Roadmap "Audit info" | **Gap** (G10) |
| Inspect window | Window title only (auto caption) | **Gap** (G3, G5) |
| Metadata | Environment block in reports | Partly |
| OCR | None | **Gap** (G4) |
| QR code, index folder, remote storage, clipboard viewer, borderless window, monitor test, network monitor | None | Skip |
| **Workflows** | | |
| Any hotkey for any task | Fixed F8, F9, F10, Shift+F10, F11 | **Gap** (G1) |
| Per-hotkey after-capture workflows | None | Partly covered by G2 (quick bar); full workflows: Skip |
| Command line | `snapdoc-report` folder to report (any format) | Have (capture CLI: Skip, Playwright hook is out of scope) |
| Setup, portable, Microsoft Store, Steam | Installer and portable zip from CI | Have; store listing: later (code-signing first) |

**Tally by table row:** 8 Have, 6 Partly, 17 Gap, 9 Skip. Many rows group several ShareX items; most of
ShareX's 30+ single-purpose tools fall under Skip.
SnapDoc's own lead that ShareX lacks: steps, captions from window titles, click recorder, Pass/Fail/Blocked,
expected vs actual, results summary, environment block, cover page, contents, logo, Word/PDF/HTML/Markdown/JSON.

## 4. The gaps worth building, ranked, and how to build them better

| # | Gap | Value (1-5) | Rivals with it | Effort | Risk |
|---|---|---|---|---|---|
| G1 | Custom hotkeys + conflict check | 5 | ShareX, Snagit, Greenshot | M | Low |
| G2 | Post-capture quick bar + mini mode | 5 | ShareX 22, CleanShot, Snipping Tool | M | Low |
| G3 | Smart click captions (UI Automation) | 5 | Steps Recorder (retired), Scribe, Tango | M | Medium |
| G5 | Better region picker: magnifier, snap to window/control, pointer | 4 | ShareX, Snagit, Greenshot | M | Low |
| G4 | Local OCR + sensitive-data auto-redact | 5 | Snagit, Snipping Tool, ShareX (OCR only) | L | Medium |
| G6 | Step clips (MP4/GIF) + instant replay | 4 | ShareX, Snagit, Snipping Tool, Jam | L | High |
| G7 | Scrolling capture | 4 | ShareX, Snagit, CleanShot | L | High |
| G8 | Before/after compare | 4 | ShareX (comparer); no evidence tool | M | Low |
| G9 | More marks: pen, callout, spotlight, magnify, cut out, eraser | 3 | ShareX, Snagit, PixPin | S each | Low |
| G10 | Evidence hash (SHA-256) + verify | 4 (regulated teams) | ShareX hash tool; none in reports | M | Low |
| G11 | Pin a reference image on screen | 2 | ShareX, Snipaste, PixPin | S | Low |
| G12 | Pixel ruler / measure | 2 | ShareX, Shottr, PowerToys | S | Low |

G3 and G5 share one new piece: "which UI element is under this point?" (Windows UI Automation). Build that
module once, first, like `window_info.py` (Windows only, `None` elsewhere).

### G1. Custom hotkeys and a conflict check (M)
- **Problem:** SnapDoc listens for F8, F9, F10, Shift+F10 and F11 everywhere while it runs (Confirmed in code,
  `capture_flow.py`, `recorder_flow.py`). The listener (pynput) does not swallow the key, so the app under test
  reacts too (Likely; not yet seen on Windows): F11 makes a browser go full screen during the window capture;
  F10 opens the menu bar; **Shift+F10 opens the context menu** **[Standard: Microsoft's Windows keyboard
  shortcuts]**, which then lands in the "repeat region" screenshot; F9/F10/F11 are breakpoint and step keys in
  Visual Studio and VS Code. Testers can't use those keys normally while SnapDoc runs.
- **ShareX:** any task can get any key. Strong, but the hotkey screen is a long technical list.
- **Better:** a short "Shortcuts" page with one row per action and "press the new keys" recording; three presets
  (F-keys, Print Screen family like Snipping Tool and ShareX, Ctrl+Shift+digits). On Windows, register keys with
  the system hotkey API (`RegisterHotKey`), which keeps the key away from the app under test and **reports
  when another app already owns it**, so SnapDoc can say "Print Screen is used by another app" instead of
  failing silently.
- **Done when:** Given F11 is reassigned to Ctrl+Shift+3, when the tester presses F11 in a browser, then the
  browser goes full screen and SnapDoc does nothing. Given a key another app owns, when it is chosen, then a
  warning names the key and the old key stays.

### G2. Post-capture quick bar and mini mode (M)
- **Problem:** after a hotkey capture the tester must go back to SnapDoc's window to caption, set Pass/Fail or
  mark up, or do it all at the end and forget details.
- **Others:** CleanShot X shows a small overlay after every capture (copy, save, annotate, drag out). ShareX 22.1
  rebuilt its floating capture bar with bigger buttons. Snipping Tool shows a notification.
- **Better:** a small always-on-top card in the screen corner after each capture: thumbnail, a caption box
  pre-filled from the window title (G3), **✓ Pass / ✕ Fail**, "Mark up", "Undo capture". It fades after a few
  seconds and never takes focus unless clicked. **Mini mode** folds the main window into a slim floating bar:
  Region · Window · Full · Record · "Steps 12" · Export. A whole test run never leaves the app under test.
- **Done when:** Given a capture with F10, when the tester types a caption in the quick card and clicks Fail,
  then the new step has that caption and Fail status, and focus returns to the app under test.

### G3. Smart click captions with UI Automation (M)
- **Problem (Confirmed):** recorder steps read "Click in <window title>". The retired Windows Steps Recorder said
  which control was clicked (for example "left click on 'Sign in' (button)"). SnapDoc's replacement is weaker
  than the tool it replaces.
- **Others:** Scribe and Tango read the web page (DOM), so they work in browsers only. Snagit Step Capture adds
  AI text.
- **Better:** at each click, ask Windows UI Automation for the element under the pointer (name and type, for
  example "Sign in" button, "Email" text box) and write "Click **Sign in** button in Login - Edge". Works in any
  app that supports accessibility, offline, with no AI model. Fall back to the window title (today) when the
  element has no name. Typed text is **never** recorded (privacy) **[Our choice]**.
- **Done when:** Given the recorder is on, when the tester clicks a button named "Save", then the step caption
  reads "Click Save button in <window>". Given an element with no name, then the caption is today's text.

### G4. Local text recognition (OCR) and one-click sensitive-data redaction (L, split into 4-5 cards)
- **Problem:** evidence goes to people who must not see customer data or secrets; today the tester finds and
  blurs every value by hand.
- **Others:** ShareX 22.5 switched to local PaddleOCR (100+ languages, no language packs) but OCR is a separate
  tool that just shows text. Snagit Smart Redact finds addresses, card numbers, emails, faces, IPs, phones and
  URLs, then covers them. Snipping Tool's Text Extractor copies text; its Quick redact hides emails and phones.
- **Better:**
  1. OCR each step on the PC in the background; never upload **[Our choice]**.
  2. "Find sensitive data" proposes Redact marks (dashed outline) for emails, phone numbers, card numbers
     (checked with the Luhn checksum), IBANs, IP addresses, and secrets such as API keys and JWT tokens. The
     tester reviews them: Accept all, or click to drop one. They are normal marks: undo, move, delete.
  3. **Redact everywhere:** "this email appears on 7 steps; redact all 7".
  4. Auto-redact uses solid boxes or secure pixelation (new pixels, not a blur of the old ones, as Flameshot 13
     does), because blur can sometimes be reversed **[Best practice]**.
  5. The text is reused: "Copy text" on a step, searchable sessions, and text in HTML/JSON/Markdown exports.
  6. The report may say "Sensitive-data check run on 12 of 12 steps".
- **Engine:** RapidOCR (Apache-2.0, ONNX, the PaddleOCR model family that ShareX chose) as an optional download so
  the installer stays small. Windows' built-in OCR is free, but Microsoft's docs say it is supported only for
  apps with package identity (MSIX), so it needs a spike before we rely on it. Decide in an ADR.
- **Risks:** model size (about 10-90 MB), small UI fonts, missed values. Present it as help, not a guarantee:
  the tester stays responsible.
- **Done when:** Given a step showing "jane@example.com", when the tester clicks Find sensitive data, then a
  proposed redact mark covers the email and nothing is changed until they accept it.

### G5. A better region picker (M, 3 small cards)
- **Others:** ShareX's region capture has a magnifier, crosshair and window detection under the mouse; Snagit
  and Greenshot have similar loupes.
- **Better:** a magnifier with a pixel grid, the selection size in pixels and the colour under the pointer
  (hex, copy with C) — this is the colour picker; arrow keys nudge the edge by 1 px; hover highlights the window
  **or the single control** under the mouse (from the G3 module) so one click captures exactly that dialog or
  button with no stray pixels; an "Include mouse pointer" option draws the cursor into the capture.
- **Done when:** Given the region overlay, when the mouse rests on a dialog's OK button, then the button's
  rectangle is highlighted and a click captures exactly that rectangle.

### G6. Step clips and instant replay (L, needs an ADR first)
- **Others:** ShareX 22 records natively up to 120 fps plus GIF. Snipping Tool records MP4 and exports GIF (first
  30 s). Snagit sends video to Camtasia Online. Jam's "instant replay" saves the last ~2 minutes, but only for
  web pages, and only page code, not pixels.
- **Better:**
  1. A step can hold a short clip (MP4) as well as a picture. Word and PDF can't play video, so reports show the
     first frame with a ▶ badge and a link to the clip in a `clips/` folder; HTML plays it.
  2. **Instant replay for any app:** an optional rolling buffer of the last 30 s (low frame rate, kept in memory,
     never written to disk until saved). The bug appears, the tester presses one key, and the last 30 s become a
     step. No need to have been recording. Off by default with a visible indicator **[Our choice]**.
  3. Clicks (and optionally key names, never typed text) are shown in the clip.
  4. Trim start and end only. No video editor.
- **Tech:** Windows Graphics Capture (Windows 10 2004+) through a library such as `windows-capture`, encoding with
  PyAV/FFmpeg. The ADR must check file size, CPU use and the encoder's licence (FFmpeg builds can be LGPL or GPL).

### G7. Scrolling capture (L, start with a spike)
- **Others:** ShareX stitches each new frame to the last; users report it often returns only the first frame on
  animated pages, video or hover effects. CleanShot auto-scrolls but some sites block it. Snipping Tool has none.
  Browser "full page" capture works on web pages only.
- **Better:** two modes: **auto-scroll** (use UI Automation's scroll commands where the app supports them,
  otherwise the mouse wheel) and **manual** (the tester scrolls; SnapDoc stitches as they go, which works where
  automation is blocked). Detect sticky headers and footers (rows that never change) and keep them once. Show the
  growing image live with a Stop button. If stitching fails, say so and offer "save as separate steps" instead
  of a broken picture. Very tall results split across report pages automatically.

### G8. Before/after compare (M)
- **Others:** ShareX 21 added an image comparer (few details published). Automated visual-testing services
  (Percy and others) show diffs for web builds; no manual evidence tool does.
- **Better:** pick two steps (or a step and a reference image): side by side, a slider, or a difference overlay
  with a tolerance that ignores anti-aliasing noise (like the pixelmatch library). Save the result as a new step
  "Step 3 vs reference: 2.4 % different", with both images in the report. Uses: "bug fixed" proof (before and
  after the fix) and regression evidence.

### G9. More marks (S each)
Freehand pen; callout (speech balloon); spotlight (dim everything outside a box); magnify (a zoomed circle of a
small area); cut out (remove a horizontal or vertical strip from a tall screenshot); smart eraser (fill an area
with the surrounding colour). Each one gets a letter key and stays non-destructive like today's marks.

### G10. Evidence hash and verify (M, already on the roadmap as "Audit info")
ShareX only has a separate hash checker. SnapDoc can do more: a SHA-256 of each screenshot and of the report,
shown in the report and JSON, a signer/approver block, and `snapdoc-report --verify` to prove nothing changed.
Regulated teams buy for this (Test Evidence Suite targets them). Move it up once G1-G5 are done.

### G11. Pin a reference on screen (S)
Pin the expected design, or the previous step, above the app under test with an opacity slider and click-through,
to compare live. Lower priority.

### G12. Pixel ruler (S)
Measure the distance between two points in a step, in pixels, as a removable mark. Lower priority.

## 5. Why SnapDoc looks outdated, and what to change

Seen in the offscreen render at 1280 x 800 (pictures from `scripts/render_ui.py`). Linux has no Segoe UI
Variable, so text widths differ: check U1 on Windows.

| # | What you see | Status | Change |
|---|---|---|---|
| U1 | Toolbar labels cut off: "R…n", "Full…reen", "Exp…ord" | Likely (font) | When space runs out, switch the command bar to icons with tooltips instead of cutting words **[Best practice]** |
| U2 | The Report settings form is always open and takes about a quarter of the width (13+ fields) | Confirmed | Show only Test case ID, Tester and Environment in a thin header strip; move Layout, Watermark and the rest into the Export dialog with a live preview. Testers fill most of it once per run |
| U3 | Folding the settings panel leaves a blank strip about 250 px wide; the canvas does not grow | Confirmed (render) | Give the freed space to the canvas |
| U4 | Group titles sit outside double-bordered boxes and the scroll bar overlaps the frame | Confirmed (render) | Flat "settings cards" with a heading and no nested borders (Windows 11 Settings style) |
| U5 | The caption is one line under the image; long captions scroll out of sight | Confirmed | A 2-3 line box that grows, above the image, with "Step 2" as a heading, like a Scribe/Tango step card |
| U6 | Pass/Fail are small buttons at the bottom edge | Confirmed | Put the result next to the caption as a coloured chip and colour the step-list row edge |
| U7 | Plain window; no Windows 11 backdrop | Confirmed | Mica backdrop on Windows 11 (build 22621+) through `DwmSetWindowAttribute` **[Standard: Microsoft's Mica guidance]**; fall back to today's colours |
| U8 | Nothing guides a first-time user except the empty state | Confirmed | A 3-tip first-run strip (capture, caption and status, export) that can be dismissed |
| U9 | Every edit needs the big window | Confirmed | G2: quick bar and mini mode |

## 6. What not to build, and why

| ShareX feature | Why not |
|---|---|
| Upload to hosts, custom uploaders, URL shortener, share QR | Owner's scope decision (2026-12-02); evidence must not leave the PC by accident |
| Layered photo editor, pixel-art editor, 200+ image effects, background remover | Not testers' work, and changing pixels weakens evidence |
| Beautifier (backgrounds, shadows) | Changes how evidence looks; at most a report-only frame later |
| Video converter, player, thumbnailer | Use the OS player; SnapDoc only records and trims |
| QR code, index folder, remote storage, clipboard viewer, borderless window, monitor test, network monitor | Unrelated to test evidence |
| Full after-capture workflows and running external programs | Power-user complexity is ShareX's most common complaint; the quick bar covers the need |

## 7. Order of rounds (owner's choice, 2026-12-09)

The owner chose privacy first (answer 5 in §8). After that: visible wins, then what unblocks other work, then the
risky items behind a spike or ADR.

| Round | Theme | Items | New dependency? |
|---|---|---|---|
| 9 | Privacy and text | ADR (OCR engine), G4 OCR, sensitive-data finder, review UI, redact everywhere, copy text | Yes: OCR runtime + model (optional download) |
| 10 | Modern feel | U3, U1, U4-U6, U2 (settings to Export), G1 hotkeys, G2 quick bar and mini mode, U7 Mica | No |
| 11 | Smarter capture | UI Automation module, G3 smart captions, G5 picker (magnifier, snap, pointer), "open session folder" | Maybe `comtypes` (UI Automation) |
| 12 | Motion | ADR (recording), G6 step clips, instant replay, GIF, trim | Yes: capture + encoder |
| 13 | Long pages and proof | G7 scrolling (spike first), G8 compare, G10 hash, G9 marks, G11 pin, G12 ruler | No (Pillow only) |

Each round is written as cards that meet the Definition of Ready before work starts. Round 9's cards: 63-70
([board](tasks/README.md)).

## 8. Owner's answers (2026-12-09)

The owner replied "yes" to questions 1-4 and not to 5. Where a question offered two options, "yes" is read as the
first one; the owner can change any of these.

| # | Question | Answer |
|---|---|---|
| 1 | OK to offer OCR (about 10-90 MB) and recording as optional downloads? | **Yes** |
| 2 | Keep F-keys as the default hotkeys, or move to the Print Screen family? | **Keep F-keys** as the default, with the presets and the conflict check of G1 (read from "yes") |
| 3 | Move most report settings into the Export dialog, or only fix U3-U6? | **Move them into the Export dialog** (read from "yes") |
| 4 | A memory-only instant-replay buffer, off by default? | **Yes** |
| 5 | Start with Round "modern feel", or privacy first? | **Privacy first** (not "yes" to modern feel) |

## 9. Sources (read 2026-12-09)

- ShareX README: https://github.com/ShareX/ShareX/blob/develop/README.md
- ShareX 22.0 news: https://betanews.com/article/sharex-screen-recording-native/ ,
  https://www.neowin.net/news/popular-screenshot-tool-gets-its-biggest-update-ever-adds-native-screen-recording/ ,
  https://admin365.blog/2026/10/20/sharex-22-0-0-preview-native-screen-recording-120-fps-and-rebuilt-tools/ ,
  https://x.com/ShareX/status/2112378076680122679 , https://jikefan.com/en/app/sharex/22.1
- ShareX 22.5 (PaddleOCR): https://www.tutkit.com/en/news/1216-sharex-22-5-ai-text-recognition ,
  https://theoutpost.ai/news-story/sharex-swaps-windows-text-recognition-for-a-local-ai-engine-that-reads-over-100-languages-34212/ ,
  https://en.wikipedia.org/wiki/ShareX
- ShareX tools: https://getsharex.com/docs/background-remover , https://heise.de/-11274145 ,
  https://www.neowin.net/software/sharex-2100/
- ShareX scrolling issues: https://www.Github.com/ShareX/ShareX/issues/7436 , https://www.Github.com/ShareX/ShareX/issues/7424 ,
  https://getsharex.com/docs/scrolling-screenshot
- ShareX UI complaints: https://alternativeto.net/software/sharex/about , https://www.capterra.com/p/210187/ShareX/reviews/
- Snagit: https://www.techsmith.com/snagit/whats-new/ , https://support.techsmith.com/hc/en-us/articles/42674936732685-Snagit-Windows-2026-Version-History ,
  https://www.techsmith.com/snagit/features/smart-redact/ , https://www.techsmith.com/learn/tutorials/section/snagit/step-capture/ ,
  https://support.techsmith.com/hc/en-us/articles/27009223314701 , https://www.getapp.com/collaboration-software/a/snagit/features/
- Snipping Tool: https://blogs.windows.com/windows-insider/2025/04/15/text-extractor-in-snipping-tool-begins-rolling-out-to-windows-insiders/ ,
  https://www.neowin.net/news/snipping-tool-is-finally-getting-gif-support/ ,
  https://www.lifehacker.jp/article/2601windows-snipping-tool-useful-features/
- Steps Recorder: https://support.microsoft.com/windows/apps/steps-recorder-deprecation
- Greenshot / Flameshot: https://getgreenshot.org/version-history , https://itsfoss.com/news/flameshot-13-0-release/
- CleanShot X: https://cleanshot.com/features
- Snipaste / PixPin: https://snipaste.com , https://pixpin.com/docs/pin/image
- Scribe / Tango pricing: https://dubble.so/compare/scribe-pricing , https://dubble.so/compare/tango-pricing ,
  https://www.vibrantsnap.com/blog/scribe-vs-tango
- QA evidence tools: https://github.com/KaushikDebdas/EvidenceKit , https://github.com/rkdian100/browser-test-evidence-recorder ,
  https://piratesofbugs.com/captaincapture , https://testevidence.com/
- Jam: https://jam.dev/docs/record-a-jam/instant-replay , https://g2.com/products/jam-dev/reviews
- Market size: https://thebusinessresearchcompany.com/report/screen-capture-software-global-market-report ,
  https://mordorintelligence.com/industry-reports/screen-recording-software-market
- OCR: https://github.com/RapidAI/RapidOCR , https://learn.microsoft.com/uwp/api/windows.media.ocr ,
  https://pypi.org/project/winrt-windows-media-ocr
- Recording: https://github.com/NiiightmareXD/windows-capture
- UI Automation scroll: https://learn.microsoft.com/windows/win32/api/uiautomationclient/nn-uiautomationclient-iuiautomationscrollpattern
- Visual diff: https://www.testmuai.com/free-online-tools/image-compare/ , https://browserstack.com/docs/percy/build-results/diff-highlighter
- Mica: https://learn.microsoft.com/windows/win32/api/dwmapi/ne-dwmapi-dwm_systembackdrop_type , https://pypi.org/project/win32mica/1.5
